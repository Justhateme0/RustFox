/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

// This file contains branding-specific prefs.

pref("startup.homepage_override_url", "");
pref("startup.homepage_welcome_url", "");
pref("startup.homepage_welcome_url.additional", "");
// The time interval between checks for a new version (in seconds)
pref("app.update.interval", 86400); // 24 hours
// Give the user x seconds to react before showing the big UI. default=24 hours
pref("app.update.promptWaitTime", 86400);
// URL user can browse to manually if for some reason all update installation
// attempts fail.
pref("app.update.url.manual", "https://github.com/Justhateme0/RustFox/releases");
// A default value for the "More information about this update" link
// supplied in the "An update is available" page of the update wizard.
pref("app.update.url.details", "https://github.com/Justhateme0/RustFox/releases");

// The number of days a binary is permitted to be old
// without checking for an update.  This assumes that
// app.update.checkInstallTime is true.
pref("app.update.checkInstallTime.days", 2);

// Give the user x seconds to reboot before showing a badge on the hamburger
// button. default=immediately
pref("app.update.badgeWaitTime", 0);

// Number of usages of the web console.
// If this is less than 5, then pasting code into the web console is disabled
pref("devtools.selfxss.count", 5);

pref("browser.rustfox.material", true);
pref("browser.rustfox.memory.mode", "balanced");
pref("browser.rustfox.version", "0.2.1");
pref("browser.rustfox.updates.enabled", false);
pref("app.releaseNotesURL", "https://github.com/Justhateme0/RustFox/releases");
pref("browser.sessionstore.restore_on_demand", true);
pref("browser.newtabpage.activity-stream.logowordmark.alwaysVisible", true);

// Reserve one spare content process and reuse only compatible site pools.
pref("dom.ipc.processPrelaunch.fission.number", 1);
pref("dom.ipc.processCount.webIsolated", 2);
pref("dom.memory.memory_pressure_on_background", 1);
pref("image.mem.surfacecache.min_expiration_ms", 20000);
pref("dom.ipc.keepProcessesAlive.privilegedabout", 0);
