# Public product website

The public THE ENGINE website introduces the project, explains its product direction and provides accurate development and privacy information. It is separate from the assistant runtime and imports no user configuration or memory code.

## Content and identity

- Product identity, repository, canonical base and page metadata live in `site.json`.
- The site describes THE ENGINE as a practical AI assistant in development and uses the identity "professional engineering intelligence".
- Product direction includes practical task assistance, coding and engineering workflows, creative outputs, extensible skills, user-controlled autonomy and a cross-platform direction.
- The website must distinguish planned capabilities from features available in a tested release. It must not imply that installers, platform support, integrations or runtime safeguards exist unless they are verified and documented.
- Privacy language describes design intent: local-first execution, support for self-hosted endpoints and transparent network behaviour. Do not claim that every feature is offline or that data handling guarantees are implemented without evidence.
- The website uses original CSS/vector artwork. It does not copy assets or claims from unrelated products.
- The README remains concise. Public website links supplement repository documentation and release information.

## Discovery and access

- Each page has a unique title/description, one canonical URL and social preview metadata. The XML sitemap lists the canonical pages.
- SoftwareApplication metadata describes the project without invented ratings, operating-system availability, reviews or performance guarantees.
- The configured GitHub Pages base URL controls publication, including the project path.
- Standard useful, crawlable content supports web and AI discovery. No search rank or AI citation is guaranteed; there are no hidden instructions for answer engines.
- Navigation is keyboard-accessible, the skip link focuses main without another tab stop, layouts support narrow screens and motion honours the reduced-motion preference.
- No analytics, external scripts, external fonts or forms collect visitor data.

## Build and publication

- The standard-library builder renders a static bundle without installing the assistant or loading models.
- Public canonical URLs use HTTPS without credentials, query strings, fragments or relative path segments.
- Output directories containing unrelated files or symbolic links are rejected. A rebuild recognises its generated manifest and refuses added or missing files.
- The build emits only local CSS, a local SVG icon, static HTML, a sitemap and `.nojekyll`.
- Pull requests validate the site without deployment credentials. Public deployment is restricted to main, including manual dispatch, and uses minimum GitHub Pages/OIDC permissions. The github-pages environment permits only main deployments.
- Website changes are proposed through the repository's integration branch and promoted to main before publication. Publication does not change the repository's default branch.
