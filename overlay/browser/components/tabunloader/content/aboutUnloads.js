/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */
"use strict";

const { TabUnloader, RustFoxMemory } = ChromeUtils.importESModule(
  "moz-src:///browser/components/tabbrowser/TabUnloader.sys.mjs"
);

const { PrivateBrowsingUtils } = ChromeUtils.importESModule(
  "resource://gre/modules/PrivateBrowsingUtils.sys.mjs"
);

const get = id => document.getElementById(id);
const mib = 1024 * 1024;
function formatSize(node, bytes) {
  document.l10n.setAttributes(node, "rustfox-memory-total", { mib: bytes / mib });
}

function renderOverview(info, rows) {
  const total = RustFoxMemory.totalBytes(info);
  const tabs = rows.reduce((sum, row) => sum + row.memory, 0);
  const parent = info.memory || 0;
  formatSize(get("rf-total"), total);
  get("rf-processes").textContent = info.children.length + 1;
  get("rf-unloaded").textContent = RustFoxMemory.unloaded;

  let offset = 0;
  for (const [name, bytes] of [
    ["tabs", tabs],
    ["parent", parent],
    ["other", Math.max(0, total - parent - tabs)],
  ]) {
    formatSize(get("rf-" + name), bytes);
    const bar = get("bar-" + name);
    const width = total ? (1000 * bytes) / total : 0;
    bar.setAttribute("x", offset);
    bar.setAttribute("width", width);
    offset += width;
  }
}

function renderMode() {
  const input = document.querySelectorAll('input[name="mode"]')[RustFoxMemory.mode];
  input.checked = true;
  document.l10n.setAttributes(get("rf-explain"), "rustfox-info-" + input.value);
}

function getHost(uri) {
  if (!uri) {
    return "–";
  }
  if (uri.schemeIs("about")) {
    return uri.spec.split(/[?#]/, 1)[0];
  }
  try {
    return uri.host || uri.scheme;
  } catch {
    // Never expose local paths, credentials, query strings or data URIs.
    return uri.scheme;
  }
}

function renderRows(rows) {
  const table = document.querySelector(".tab-table > tbody");
  const template = document.querySelector("template[name=tab-table-row]");
  const message = get("no-unloadable-tab-message");
  const content = new DocumentFragment();
  message.hidden = !!rows.length;
  content.appendChild(message);
  let ordinal = 0;
  for (const item of rows) {
    const fragment = template.content.cloneNode(true);
    const row = fragment.querySelector("tr");
    const cells = row.cells;
    const badge = cells[0].firstElementChild;
    if (TabUnloader.isDiscardable(item)) {
      badge.textContent = ++ordinal;
    } else {
      document.l10n.setAttributes(
        badge, item.tab.selected ? "rustfox-memory-active" : "rustfox-memory-protected"
      );
      row.classList.add("protected");
    }
    cells[1].textContent = getHost(item.tab.linkedBrowser.currentURI);
    if (item.memory) {
      formatSize(cells[2], item.memory);
    } else {
      cells[2].textContent = "–";
    }
    document.l10n.setAttributes(cells[3], "about-unloads-last-accessed2", {
      date: item.tab.lastAccessed,
    });
    cells[4].textContent = item.weight;
    cells[5].textContent = item.sortWeight ?? "–";
    for (const [pid, entry] of item.processes) {
      if (pid < 0) {
        continue;
      }
      const label = document.createElement("span");
      const proc = entry.entryToProcessMap;
      label.classList.toggle("top-level-process", entry.isTopLevel);
      label.classList.toggle("shared-process", proc.tabSet.size > 1);
      label.textContent = pid;
      if (proc.memory) {
        document.l10n.setAttributes(label, "about-unloads-memory-in-mb-tooltip2", {
          mem: proc.memory / mib,
        });
      }
      cells[6].append(label, " ");
    }
    content.appendChild(fragment);
  }
  table.replaceChildren(content);
  get("button-unload").disabled = ordinal === 0;
  document.l10n.setAttributes(get("label-last-updated"), "about-unloads-last-updated2", {
    date: Date.now(),
  });
}

async function refreshData(unload = false) {
  if (get("rustfox-refresh").disabled) {
    return;
  }
  get("rustfox-refresh").disabled = true;
  get("button-unload").disabled = true;
  get("rf-error").hidden = true;
  try {
    if (unload) {
      await TabUnloader.unloadLeastRecentlyUsedTab(null);
    }
    renderMode();
    const [info, sorted] = await Promise.all([
      ChromeUtils.requestProcInfo(),
      TabUnloader.getSortedTabs(null),
    ]);
    const rows = sorted.filter(({ tab }) =>
      tab?.linkedBrowser?.isConnected && !tab.closing &&
      !tab.hasAttribute("pending") &&
      !PrivateBrowsingUtils.isBrowserPrivate(tab.linkedBrowser)
    );
    RustFoxMemory.measureTabs(info, rows);
    renderOverview(info, rows);
    renderRows(rows);
  } catch (error) {
    get("rf-error").hidden = false;
    console.error(error);
  } finally {
    get("rustfox-refresh").disabled = false;
  }
}

function onLoad() {
  get("rustfox-refresh").addEventListener("click", () => refreshData());
  get("button-unload").addEventListener("click", () => refreshData(true));
  document.querySelector(".rf-choice").addEventListener("change", event => {
    RustFoxMemory.setMode(event.target.value);
    renderMode();
  });
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) {
      refreshData();
    }
  });
  refreshData();
}

document.addEventListener("DOMContentLoaded", onLoad, { once: true });
