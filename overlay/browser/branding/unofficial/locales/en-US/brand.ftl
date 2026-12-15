# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.

## Firefox and Mozilla Brand
##
## Firefox and Mozilla must be treated as a brand.
##
## They cannot be:
## - Transliterated.
## - Translated.
##
## Declension should be avoided where possible, leaving the original
## brand unaltered in prominent UI positions.
##
## For further details, consult:
## https://mozilla-l10n.github.io/styleguides/mozilla_general/#brands-copyright-and-trademark

-brand-shorter-name = RustFox
-brand-short-name = RustFox
-brand-shortcut-name = RustFox
-brand-full-name = RustFox
# This brand name can be used in messages where the product name needs to
# remain unchanged across different versions (Nightly, Beta, etc.).
-brand-product-name = RustFox
-vendor-short-name = Mozilla
trademarkInfo = RustFox by #liquidated
rustfox-addons = Add-ons
rustfox-memory-mode =
    .label = Memory saver
    .aria-label = Memory saver
rustfox-memory-performance =
    .label = Performance
    .description = Keep tabs ready until the system runs low on memory.
rustfox-memory-balanced =
    .label = Balanced (default)
    .description = Unload tabs after 8 idle minutes at 832 MiB of private memory, or 5 minutes at 1,280 MiB.
rustfox-memory-eco =
    .label = Eco
    .description = Unload tabs after 3 idle minutes at 576 MiB, or 2 minutes at 1,280 MiB. Skip new tab preloading.
rustfox-keep-tab =
    .label = Always keep this tab active
rustfox-version = RustFox 0.2.1 by #liquidated
rustfox-release-check =
    .label = Check for updates
rustfox-release-checking = Checking GitHub…
rustfox-new-version = RustFox { $version } is available.
rustfox-release-current = You have the latest RustFox release.
rustfox-release-error = Could not check GitHub. Try again later.
rustfox-open-release =
    .label = View release
rustfox-release-page =
    .label = Download RustFox updates from GitHub
rustfox-release-automatic =
    .label = Check for RustFox updates at startup
    .description = Contact GitHub at most once a day after a successful check. You choose when to install.
rustfox-refresh = Refresh
rustfox-memory-link =
    .label = View memory usage and unloaded tabs
rustfox-memory-title = Memory saver
rustfox-memory-overview = Private committed memory
rustfox-memory-processes = Processes
rustfox-memory-unloaded = Auto-unloaded this session
rustfox-memory-tabs = Tabs
rustfox-memory-parent = Browser
rustfox-memory-other = Other processes
rustfox-memory-policy = Memory mode
rustfox-mode-performance = Performance
rustfox-mode-balanced = Balanced
rustfox-mode-eco = Eco
rustfox-info-performance = Keep tabs loaded until the system runs low on memory.
rustfox-info-balanced = At 832 MiB, unload tabs idle for 8 minutes. At 1,280 MiB, wait 5 minutes.
rustfox-info-eco = At 576 MiB, unload tabs idle for 3 minutes. At 1,280 MiB, wait 2 minutes.
rustfox-memory-list = Tab activity
rustfox-memory-note = Estimates divide shared processes between tabs. Private tabs are hidden.
rustfox-memory-method = How tab unloading works
rustfox-memory-details = Show technical details
rustfox-memory-protected = Protected
rustfox-memory-active = Active
rustfox-memory-total = { NUMBER($mib, maximumFractionDigits: 0) } MiB
rustfox-memory-unavailable = Couldn’t read process memory. Try refreshing.
