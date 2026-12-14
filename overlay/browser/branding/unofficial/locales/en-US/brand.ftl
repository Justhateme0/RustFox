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
    .description = Unload tabs idle for 10 minutes at 1 GiB of private memory, or 5 minutes at 1.5 GiB.
rustfox-memory-eco =
    .label = Eco
    .description = At 704 MiB of private memory, unload tabs idle for 3 minutes. Skip new tab preloading.
rustfox-keep-tab =
    .label = Always keep this tab active
rustfox-version = RustFox 0.2.0 by #liquidated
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
rustfox-memory-stats = { $mode } · { $mib } MiB of private committed memory · Tabs unloaded by Memory saver this session: { $count }
