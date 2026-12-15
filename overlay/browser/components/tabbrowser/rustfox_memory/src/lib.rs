// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

const STRIDE: usize = 4;
const GIB_KIB: u32 = 1024 * 1024;

struct Policy {
    start_mib: u32,
    stop_mib: u32,
    min_idle: u32,
    urgent_idle: u32,
}

impl Policy {
    fn for_mode(mode: u32) -> Option<Self> {
        match mode {
            1 => Some(Self {
                start_mib: 832,
                stop_mib: 640,
                min_idle: 8 * 60,
                urgent_idle: 5 * 60,
            }),
            2 => Some(Self {
                start_mib: 576,
                stop_mib: 448,
                min_idle: 3 * 60,
                urgent_idle: 2 * 60,
            }),
            _ => None,
        }
    }
}

/// One row per loaded tab: idle seconds, exclusive KiB, shared KiB share,
/// protected flag. Returns a one-based row index, or zero to stop.
pub fn choose(mode: u32, total_mib: u32, draining: bool, rows: &[u32]) -> u32 {
    let Some(policy) = Policy::for_mode(mode) else {
        return 0;
    };
    let floor = if draining {
        policy.stop_mib
    } else {
        policy.start_mib
    };
    let count = rows.len() / STRIDE;
    if total_mib < floor || count < 2 || rows.len() % STRIDE != 0 {
        return 0;
    }

    let min_idle = if total_mib >= 1280 {
        policy.urgent_idle
    } else {
        policy.min_idle
    };

    let mut best = 0;
    let mut best_score = 0;
    for (index, row) in rows.chunks_exact(STRIDE).enumerate() {
        let (age, exclusive, shared, protected) = (row[0], row[1], row[2], row[3]);
        if protected != 0 || age < min_idle {
            continue;
        }
        // Prefer releasing an entire process. Cap both memory and age bonuses.
        let score = u64::from(exclusive.min(GIB_KIB))
            + u64::from(shared.min(GIB_KIB)) / 4
            + u64::from(age.min(86_400)) * 4;
        if score > best_score {
            best = (index + 1) as u32;
            best_score = score;
        }
    }
    best
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tabs(count: u32) -> Vec<u32> {
        (0..count).flat_map(|i| [i * 60, 0, 0, 0]).collect()
    }

    #[test]
    fn thresholds_and_hysteresis() {
        let rows = tabs(20);
        for (mode, start, stop) in [(1, 832, 640), (2, 576, 448)] {
            assert_eq!(choose(mode, start - 1, false, &rows), 0);
            assert_eq!(choose(mode, start, false, &rows), 20);
            assert_eq!(choose(mode, stop, true, &rows), 20);
            assert_eq!(choose(mode, stop - 1, true, &rows), 0);
        }
        assert_eq!(choose(0, 8000, false, &rows), 0);
    }

    #[test]
    fn five_tabs_get_age_based_protection() {
        let mut rows = tabs(5);
        assert_eq!(choose(1, 2300, false, &rows), 0);
        assert_eq!(choose(2, 704, false, &rows), 5);
        rows[16] = 300;
        assert_eq!(choose(1, 1279, false, &rows), 0);
        assert_eq!(choose(1, 1280, false, &rows), 5);
        rows[16] = 600;
        assert_eq!(choose(1, 1024, false, &rows), 5);
        rows[19] = 1;
        assert_eq!(choose(1, 2048, false, &rows), 0);
    }

    #[test]
    fn selected_and_recent_tabs_never_lose_to_size() {
        let rows = [86400, u32::MAX, 0, 1, 119, u32::MAX, 0, 0, 601, 0, 0, 0];
        assert_eq!(choose(2, 2400, false, &rows), 3);
        assert_eq!(choose(1, 2400, false, &rows[..8]), 0);
    }

    #[test]
    fn exclusive_memory_beats_equal_shared_memory() {
        let rows = [0, 0, 0, 1, 600, 64000, 0, 0, 600, 0, 64000, 0];
        assert_eq!(choose(2, 2000, false, &rows), 2);
    }

    #[test]
    fn moderate_pressure_respects_the_grace_period() {
        let mut rows = [0, 0, 0, 1, 479, 80000, 0, 0];
        assert_eq!(choose(1, 950, false, &rows), 0);
        rows[4] = 480;
        assert_eq!(choose(1, 950, false, &rows), 2);
        rows[4] = 120;
        assert_eq!(choose(2, 1279, false, &rows), 0);
        assert_eq!(choose(2, 1280, false, &rows), 2);
        rows[7] = 1;
        assert_eq!(choose(2, 1280, false, &rows), 0);
    }

    #[test]
    fn never_discard_the_only_tab() {
        assert_eq!(choose(2, 4000, false, &[86400, u32::MAX, 0, 0]), 0);
        assert_eq!(choose(2, 4000, false, &tabs(9)[1..]), 0);
        assert_eq!(choose(7, 4000, true, &tabs(16)), 0);
    }
}
