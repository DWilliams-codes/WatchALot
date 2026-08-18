# Local demo operation

Every screen and API response is non-binding and moves no funds. `seed_demo`
creates synthetic data only. Provider registry mode must be `demo`; all real
Stripe, KYC, identity, authentication, valuation, shipping, external-market,
email, push, and AI integrations are unavailable.

For a local smoke path, create the isolated environment from the pinned backend
requirements, migrate local SQLite, run `python backend/manage.py seed_demo`,
then run loopback Django and Vite. The seed prints random one-time local
passwords only when it creates synthetic users and marks the synthetic moderator
as staff. Preserve `db.sqlite3` and `local_media` before any local cleanup;
they are ignored rather than removed by this project.

Auth, offer, and report endpoints use a deliberately small in-memory local
throttle. It is deterministic test/demo protection only, not a production
rate-limit, fraud, or abuse-control service.

## Licensed illustrative photography

The local visual preview bundles real, creator-attributed Pexels photographs
under the [Pexels License](https://www.pexels.com/license/). They are only
illustrative photography for this local app; neither Pexels nor the creators
endorse Watchalot, and no picture establishes a watch's identity, ownership,
condition, authenticity, reference, price, or valuation. All six final JPEGs
have EXIF metadata stripped. The application-owned source page, creator,
license URL, retrieval date (2026-08-16), SHA-256, and factual alt text are in
`frontend/src/demo/media.js` and are visible on `/demo/about`.

| Local file | Creator | Source page |
| --- | --- | --- |
| `watch-hero.jpg` | Huguenot Horology | [Pexels source](https://www.pexels.com/photo/wristwatch-time-watch-business-9131684/) |
| `watch-collection.jpg` | Huguenot Horology | [Pexels source](https://www.pexels.com/photo/close-up-of-old-fashioned-wristwatches-9131685/) |
| `watch-wrist.jpg` | Huguenot Horology | [Pexels source](https://www.pexels.com/photo/person-wearing-brown-wristwatch-while-holding-a-steering-wheel-9131840/) |
| `watch-dial.jpg` | Ahmad Kh | [Pexels source](https://www.pexels.com/photo/close-up-shot-of-a-watch-9453448/) |
| `watch-workbench.jpg` | Huguenot Horology | [Pexels source](https://www.pexels.com/photo/a-wristwatch-with-leather-strap-10688097/) |
| `watch-marketplace.jpg` | Huguenot Horology | [Pexels source](https://www.pexels.com/photo/gold-and-white-analog-watch-with-brown-leather-strap-10688098/) |

Do not add AI-generated artwork, unverified `local_media` photos, sponsored
assets, Pexels AI content, or runtime image hotlinks to the local preview.
