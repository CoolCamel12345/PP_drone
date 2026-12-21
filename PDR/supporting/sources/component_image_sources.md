# Component image sources (PDR, integration section)

Accessed 2026-12-20 by the component-integration agent using `curl` (generic browser User-Agent, one request per file, no authentication, no scraping beyond the listed product pages). Downloads were treated as untrusted data: stored in a scratch directory, type-checked with `file` (JPEG/PNG only), opened only by an image library, never executed. Product-page image URLs were taken from the retailer storefront data feeds (`<product>.js`, the same feeds cited in the [source register](source_register.md), S3) or, for iFlight and SkyRC, from the page `og:image` meta tag.

Use: **manufacturer/retailer images, used for identification only.** They are third-party content; copyright remains with the publisher. They are not dimensioned, no geometry was traced from them, and no dimension in the PDR is taken from them. Cards are in `PDR/figures/components/<id>_photo.png`.

| Card | Publisher | Page URL | Image URL | HTTP | Bytes | SHA-256 (downloaded file) |
|---|---|---|---|---|---|---|
| motor_photo.png | iFlight | https://shop.iflight.com/xing2-1404-toothpick-ultralight-build-unibell-pro3383 | https://cdn.iflight.com/oss/20260717/085900/admin15/43313.png | 200 | 232725 | `f5c4c436c7ef026a6ad30cb7936e9f2f7807e8f1f63b5b92e55bc7047d297785` |
| prop_photo.png | RaceDayQuads (retailer) | https://www.racedayquads.com/products/gemfan-hurricane-3016-durable-tri-blade-3-prop-4-pack-1-5mm-choose-your-color | https://cdn.shopify.com/s/files/1/1285/4651/products/gemfan-gemfan-hurricane-3016-durable-tri-blade-3-prop-4-pack-1-5mm-choose-your-color-prop-13720602050673.jpg | 200 | 18020 | `4126c6dff9174201566fee32c5884f4be33a1c251e0d026f57f3676d8afa2619` |
| aio_fc_photo.png | BETAFPV | https://betafpv.com/products/f4-2-3s-20a-aio-fc-v1 | https://cdn.shopify.com/s/files/1/1778/6615/files/567042f830a15bcefdc659371169a57e_c3a729eb-80b1-4c32-a3f6-01c8ecf745cb.jpg | 200 | 189712 | `a4d18bbc0fc9fe4d3a29f5236cb5736980cd54fa132c65c369b6fd07a9245c2f` |
| battery_photo.png | RaceDayQuads (retailer) | https://www.racedayquads.com/products/rdq-series-11-1v-3s-650mah-80c-lipo-micro-battery-square-type-xt30 | https://cdn.shopify.com/s/files/1/1285/4651/files/gnb-rdq-series-11-1v-3s-650mah-80c-lipo-micro-battery-square-type-xt30-battery-30742537797745.jpg | 200 | 20067 | `c1a5537f97c0304dd186fd237ba2d06310927ab338362ee25cf0f8414e8cb589` |
| radio_photo.png | RadioMaster | https://radiomasterrc.com/products/pocket-radio-controller-m2 | https://cdn.shopify.com/s/files/1/0701/8066/7584/files/POCKET-1000x1000-Charcoal-1.jpg | 200 | 86232 | `ea55ae5085c7b4c806ab469df5f4506d563f37074221b338d8d70da14bbf9657` |
| charger_photo.png | SkyRC | https://www.skyrc.com/e3S | https://www.skyrc.com/image/cache/catalog/product/thumbimg/V2/charger/100219-900x900.png | 200 | 315474 | `7987026a864662bcfaf8709797784ab4257d05ac3304f5b4b3a298bcba8ae04e` |
| xt30_photo.png | RaceDayQuads (retailer) | https://www.racedayquads.com/products/xt30-pigtail-w-capacitor | https://cdn.shopify.com/s/files/1/1285/4651/products/fpvelite-16awg-xt30-pigtail-w-capacitor-hardware-12099001155697.jpg | 200 | 14262 | `d006405d1d6bc70ce3f2904e3b24433cd2a8ddf93509f6c1a5b54b4977a024b4` |
| strap_photo.png | RaceDayQuads (retailer) | https://www.racedayquads.com/products/rdq-180mm-kevlar-micro-battery-strap-w-woven-rubber-grip-metal-buckle-3pk | https://cdn.shopify.com/s/files/1/1285/4651/products/victope-rdq-180mm-kevlar-micro-battery-strap-w-woven-rubber-grip-metal-buckle-3pk-strap-13121230700657.jpg | 200 | 13904 | `e283f3f0a74b10b636212e0fb054dcf3c2238d722b73af6de5a7a2345c67ce55` |

## Identity caveats recorded on the cards
- **motor:** image is the `og:image` of the 3000KV product page (shop.iflight.com, product pro3383). The variant is not verifiable from the image. Image URL fetched with the page's cache-busting query string removed is the same file.
- **prop:** retailer photo; colour differs by listing (grey, blue, yellow in stock). No official Gemfan page was found (see component_research.md).
- **aio_fc:** BETAFPV storefront photo. It is not dimensioned. The photo and the wiring-diagram image are **not** used to infer outline, hole diameter or motor-pad labels (all unpublished).
- **battery:** RDQ product photo. The balance-lead connector type is not stated by the seller and is not read from the photo.
- **radio:** RadioMaster product photo; colour/variant not asserted. Ground equipment.
- **charger:** SkyRC product image (SK-100219). BOM status is *proposed*; US plug SKU unresolved. Ground equipment.
- **xt30:** shows the *spare* 16AWG XT30 pigtail with capacitor (ANC-01, proposed, qty 0). It illustrates the XT30 interface only; it is not the lead on the baseline pack or the AIO cord.
- **strap:** RDQ 180 mm Kevlar strap (ANC-09, proposed). Thickness unpublished; route through the plates not designed.

## Other files fetched and reviewed but NOT used on a card
| File | URL | SHA-256 | Reason |
|---|---|---|---|
| BETAFPV AIO wiring diagram (S2) | https://cdn.shopifycdn.net/s/files/1/1778/6615/files/f4b3da9554de4e60ffd11b8edcb16ff8_6ff533fa-d647-4c34-8ac3-d77d199b1202.jpg | `f9c1f01ee90029d8094a32f82f40c4dea838df26d183065f769b6766047cc283` | cited only as pad-label evidence in component_research.md; not dimensioned |
| iFlight XING2 1404 3000KV test-report image (S7) | https://shop.iflight.com/image/catalog/TEST%20REPORT/XING2-1404-3000KV.png | `9c6c21b4de7fc940b27dd25f9bcc8a59248a4cca78053ceaafeefc1169874b01` | spec/test table, not a product photo |

## Failures
None. All eight card images returned HTTP 200 and were valid JPEG/PNG. (iFlight and SkyRC HTML pages were fetched only to read the `og:image` meta tag.) Nothing needed substituting.

## Envelope renders (generated, not photographs)
`PDR/figures/components/{motor,prop,aio_fc_placeholder,battery}_envelope.png` are Blender renders labelled *ILLUSTRATIVE RENDER (envelope from published dimensions)*, built from `component_data.json` values by `PDR/scripts/integration/build_integration.py`. The AIO render is a **placeholder 32 x 32 mm board** with only the published 26 x 26 mm pattern marked; its outline is not the real board.
