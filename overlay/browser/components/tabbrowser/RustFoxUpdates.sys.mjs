/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at https://mozilla.org/MPL/2.0/. */

import { setTimeout, clearTimeout } from "resource://gre/modules/Timer.sys.mjs";

const API = "https://api.github.com/repos/Justhateme0/RustFox/releases";
const PAGE = "https://github.com/Justhateme0/RustFox/releases";
const PREF = "browser.rustfox.updates.";
const CURRENT = Services.prefs.getStringPref("browser.rustfox.version", "0.2.0");

export function newestVersion(releases) {
  let newest = CURRENT;
  for (const release of releases) {
    const version = /^v(\d{1,5}\.\d{1,5}\.\d{1,5})$/.exec(release.tag_name)?.[1];
    if (
      version &&
      !release.draft &&
      Services.vc.compare(version, newest) > 0 &&
      release.assets?.some(a => a.name === "RustFox-" + version + "-win64-setup.exe") &&
      release.assets.some(a => a.name === "SHA256SUMS.txt")
    ) {
      newest = version;
    }
  }
  return newest === CURRENT ? null : newest;
}

export async function checkForUpdate() {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 10000);
  try {
    const response = await fetch(API, {
      credentials: "omit",
      referrerPolicy: "no-referrer",
      redirect: "error",
      cache: "no-store",
      signal: controller.signal,
    });
    if (!response.ok) {
      throw new Error("Release check HTTP " + response.status);
    }
    const version = newestVersion(await response.json());
    Services.prefs.setIntPref(PREF + "checked", Math.floor(Date.now() / 1000));
    return version;
  } finally {
    clearTimeout(timer);
  }
}

export const RustFoxUpdates = {
  async init() {
    const now = Math.floor(Date.now() / 1000);
    if (
      !Services.prefs.getBoolPref(PREF + "enabled", false) ||
      now - Services.prefs.getIntPref(PREF + "checked", 0) < 86400
    ) {
      return;
    }
    const { BrowserWindowTracker } = ChromeUtils.importESModule(
      "resource:///modules/BrowserWindowTracker.sys.mjs"
    );
    const win = BrowserWindowTracker.getTopWindow({ private: false });
    if (!win) {
      return;
    }
    const version = await checkForUpdate().catch(() => null);
    if (!version || win.closed || !Services.prefs.getBoolPref(PREF + "enabled", false)) {
      return;
    }
    win.gNotificationBox.appendNotification(
      "rustfox-update",
      {
        label: { "l10n-id": "rustfox-new-version", "l10n-args": { version } },
        priority: win.gNotificationBox.PRIORITY_INFO_MEDIUM,
      },
      [{
        "l10n-id": "rustfox-open-release",
        callback() {
          win.openTrustedLinkIn(PAGE + "/tag/v" + version, "tab");
        },
      }]
    );
  },
};
