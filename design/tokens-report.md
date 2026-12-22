# Token report: the portfolio's theme

## Names (step G4)

The proposed semantic names (`color.background.ground` and so on) are **adjusted, not taken as written**: in this format the CSS name is the leaf name, so a dotted name would rename every custom property. Each token keeps its CSS name. A token whose name says a role is now tier `semantic`; a step of a scale (`--s1` to `--s7`) and the one raw colour (`--orange`) stay `primitive`.

| Name | Set | Type | Value | Tier |
|---|---|---|---|---|
| `--orange` | light | color | `#FF5A1F` | primitive |
| `--on-orange` | light | color | `#161614` | semantic |
| `--ground` | light | color | `#EFECE3` | semantic |
| `--ink` | light | color | `#161614` | semantic |
| `--quiet` | light | color | `#5E5B53` | semantic |
| `--hi-fg` | light | color | `#161614` | semantic |
| `--hi-bg` | light | color | `#FF5A1F` | semantic |
| `--x-edge` | light | color | `#161614` | semantic |
| `--topo-a` | light | number | `.5` | semantic |
| `--topo-ai` | light | number | `.9` | semantic |
| `--sans` | light | fontFamily | `"Archivo", "Arial Narrow", Arial, sans-serif` | semantic |
| `--mono` | light | fontFamily | `"Space Mono", ui-monospace, Menlo, Consolas, monospace` | semantic |
| `--band-rule` | light | dimension | `3px` | semantic |
| `--row-rule` | light | dimension | `1.5px` | semantic |
| `--pad` | light | dimension | `14px` | semantic |
| `--wrap` | light | dimension | `1440px` | semantic |
| `--gut` | light | string | `max(0px, (100vw - var(--wrap)) / 2)` | semantic |
| `--edge` | light | string | `calc(var(--pad) + var(--gut))` | semantic |
| `--s1` | light | dimension | `4px` | primitive |
| `--s2` | light | dimension | `8px` | primitive |
| `--s3` | light | dimension | `12px` | primitive |
| `--s4` | light | dimension | `16px` | primitive |
| `--s5` | light | dimension | `24px` | primitive |
| `--s6` | light | dimension | `32px` | primitive |
| `--s7` | light | dimension | `48px` | primitive |
| `--bar-h` | light | string | `clamp(44px, 40px + .6vw, 56px)` | semantic |
| `--rh-gap` | light | dimension | `var(--s4)` | semantic |
| `--rh-row` | light | dimension | `var(--s4)` | semantic |
| `--rh-head` | light | dimension | `var(--s5)` | semantic |
| `--rh-cell` | light | dimension | `var(--s4)` | semantic |
| `--lh-label` | light | number | `1.6` | semantic |
| `--measure` | light | string | `30em` | semantic |
| `--t-body` | light | string | `clamp(17px, 15.6px + .22vw, 20px)` | semantic |
| `--t-small` | light | string | `clamp(15px, 14px + .2vw, 18px)` | semantic |
| `--t-lead` | light | string | `clamp(19px, 16.6px + .5vw, 27px)` | semantic |
| `--t-label` | light | string | `clamp(11px, 10.2px + .11vw, 13px)` | semantic |
| `--t-h3` | light | string | `clamp(28px, 22px + 1.1vw, 48px)` | semantic |
| `--shot` | light | string | `min(68vw, 260px)` | semantic |
| `--topo-grow` | light | number | `.06` | semantic |
| `--topo-breath` | light | duration | `8s` | semantic |
| `--ground` | dark | color | `#131311` | semantic |
| `--ink` | dark | color | `#ECE8DE` | semantic |
| `--quiet` | dark | color | `#9A968B` | semantic |
| `--hi-fg` | dark | color | `#FF5A1F` | semantic |
| `--hi-bg` | dark | color | `transparent` | semantic |
| `--x-edge` | dark | color | `#131311` | semantic |
| `--topo-a` | dark | number | `.45` | semantic |
| `--topo-ai` | dark | number | `.85` | semantic |
| `--ground` | dark | color | `#131311` | semantic |
| `--ink` | dark | color | `#ECE8DE` | semantic |
| `--quiet` | dark | color | `#9A968B` | semantic |
| `--hi-fg` | dark | color | `#FF5A1F` | semantic |
| `--hi-bg` | dark | color | `transparent` | semantic |
| `--x-edge` | dark | color | `#131311` | semantic |
| `--topo-a` | dark | number | `.45` | semantic |
| `--topo-ai` | dark | number | `.85` | semantic |
| `--pad` | min-width-560px | dimension | `24px` | semantic |
| `--pad` | min-width-768px | dimension | `32px` | semantic |
| `--pad` | min-width-1024px | dimension | `40px` | semantic |
| `--shot` | min-width-1024px | string | `280px` | semantic |
| `--rail` | min-width-1024px | string | `calc((min(100vw, var(--wrap)) - 2 * var(--pad)) / 4)` | semantic |
| `--pad` | min-width-1440px | dimension | `56px` | semantic |
| `--shot` | min-width-1440px | string | `300px` | semantic |
| `--pad` | min-width-1920px | dimension | `64px` | semantic |
| `--wrap` | min-width-1920px | dimension | `1680px` | semantic |
| `--shot` | min-width-1920px | string | `320px` | semantic |
| `--lab` | topo-n | number | `1.25` | semantic |
| `--lab` | topo-w | number | `1.95` | semantic |
| `--lab` | min-width-460px-topo-n | number | `1.1` | semantic |
| `--lab` | min-width-560px-topo-n | number | `.9` | semantic |
| `--lab` | min-width-1024px-topo-w | number | `1.45` | semantic |
| `--lab` | min-width-1280px-topo-w | number | `1.15` | semantic |
| `--lab` | min-width-1440px-topo-w | number | `1.05` | semantic |
| `--lab` | min-width-1920px-topo-w | number | `.8` | semantic |
| `--topo-grow` | topo-g0 | number | `0` | semantic |
| `--topo-grow` | topo-g20 | number | `.02` | semantic |
| `--topo-grow` | topo-g25 | number | `.025` | semantic |
| `--topo-grow` | topo-g30 | number | `.03` | semantic |
| `--topo-grow` | topo-g35 | number | `.035` | semantic |
| `--topo-grow` | topo-g40 | number | `.04` | semantic |
| `--topo-grow` | topo-g45 | number | `.045` | semantic |
| `--topo-grow` | topo-g50 | number | `.05` | semantic |
| `--topo-grow` | topo-g55 | number | `.055` | semantic |
| `--topo-grow` | topo-g60 | number | `.06` | semantic |
| `--sq-top` | min-width-768px-project | alias | `var(--s2)` | semantic |
| `--sq-gap` | min-width-768px-project | alias | `var(--s2)` | semantic |
| `--sq-gap` | container-min-width-248px-project-a-project-row | alias | `var(--rh-gap)` | semantic |
| `--sq-top` | container-min-width-276px-project-a-project-row | alias | `var(--rh-gap)` | semantic |
| `--rh-cell` | max-width-767px | dimension | `var(--s3)` | semantic |
| `--ground` | print | color | `#EFECE3` | semantic |
| `--ink` | print | color | `#161614` | semantic |
| `--quiet` | print | color | `#5E5B53` | semantic |
| `--hi-fg` | print | color | `#161614` | semantic |
| `--hi-bg` | print | color | `#FF5A1F` | semantic |
| `--x-edge` | print | color | `#161614` | semantic |
| `--pad` | print | dimension | `0px` | semantic |
| `--gut` | print | string | `0px` | semantic |

## Literals replaced by the token they equal (step G4)

None of the hard-coded values listed below equals a token: the extractor lists only those that do not. The literals that **did** equal a token are not in that list; these were replaced in `design/theme.css`:

- `4px 8px 12px 16px 24px` in `padding` and in `top`/`right` offsets: `var(--s1)` to `var(--s5)`.
- `max-width: 30em`: `var(--measure)`.
- the print rule's `border-bottom-width: 1.5px`: `var(--row-rule)`.

Left as literals, although a token has the same value: the same numbers in another role (a `3px` focus outline is not `--band-rule`, a `14px` or `40px` type size is not `--pad`, a `16px` or `24px` box size is not a space step), values inside a `font` shorthand, `clamp()` ends of type sizes, and one `line-height: 1.6` of a link that is not a label.

## Hard-coded values that match no token

52 distinct values.

| Type | Value | Count | Properties | Lines |
|---|---|---|---|---|
| dimension | `11px` | 14 | font-size, font | 501, 664, 702, 776, 836, 951, 1235, 1236 … |
| dimension | `2px` | 14 | outline-offset, outline, padding, margin-bottom, margin-right, stroke-width | 336, 568, 574, 594, 717, 1095, 1180, 1201 … |
| dimension | `20px` | 8 | font-size, font | 453, 492, 846, 867, 948, 1114, 1327, 1466 |
| dimension | `30px` | 8 | font-size, font | 450, 592, 716, 721, 1324, 1383, 1418, 1466 |
| dimension | `17px` | 7 | font, font-size | 846, 863, 932, 1091, 1102, 1179, 1182 |
| dimension | `1px` | 7 | width, height, border-bottom-width | 1197, 1197, 1364, 1364, 1399, 1399, 1531 |
| dimension | `22px` | 7 | font, font-size | 592, 632, 716, 1091, 1266, 1269, 1324 |
| dimension | `44px` | 7 | padding-right, font-size, margin, margin-right | 590, 595, 623, 624, 861, 867, 1039 |
| dimension | `13px` | 6 | font-size | 902, 1020, 1102, 1114, 1179, 1182 |
| dimension | `6px` | 6 | padding, margin-bottom, margin-top | 389, 570, 570, 593, 718, 1326 |
| dimension | `15px` | 5 | font-size | 876, 934, 953, 1020, 1091 |
| dimension | `-3px` | 3 | outline-offset | 896, 1072, 1167 |
| dimension | `10px` | 3 | padding, font-size | 713, 989, 1269 |
| dimension | `112px` | 3 | font-size | 595, 861, 1001 |
| dimension | `18px` | 3 | font-size, font | 1020, 1093, 1317 |
| dimension | `19px` | 3 | font-size | 998, 1383, 1418 |
| dimension | `26px` | 3 | font-size | 454, 605, 867 |
| dimension | `9rem` | 3 | grid-template-columns | 758, 768, 1058 |
| dimension | `-2px` | 2 | margin-left, margin-right | 1508, 1508 |
| dimension | `.75px` | 2 | border-top-width | 1540, 1548 |
| dimension | `11rem` | 2 | grid-template-columns | 772, 1469 |
| dimension | `1200px` | 2 | width | 1171, 1177 |
| dimension | `120px` | 2 | font-size | 491, 1460 |
| dimension | `128px` | 2 | font-size | 721, 1039 |
| dimension | `28px` | 2 | min-height, font | 390, 846 |
| dimension | `48rem` | 2 | min-width | 1352, 1387 |
| dimension | `52px` | 2 | min-width, font | 389, 592 |
| dimension | `-1px` | 1 | margin-right | 1510 |
| dimension | `-4px` | 1 | margin | 425 |
| dimension | `12rem` | 1 | grid-template-columns | 1472 |
| dimension | `140px` | 1 | font-size | 1311 |
| dimension | `15rem` | 1 | grid-template-columns | 1066 |
| dimension | `168px` | 1 | font-size | 356 |
| dimension | `18rem` | 1 | min-width | 1479 |
| dimension | `200px` | 1 | width | 897 |
| dimension | `260px` | 1 | font-size | 491 |
| dimension | `30rem` | 1 | min-width | 1182 |
| dimension | `32rem` | 1 | max-width | 410 |
| dimension | `34px` | 1 | font-size | 1327 |
| dimension | `36px` | 1 | font-size | 1269 |
| dimension | `42px` | 1 | font-size | 1004 |
| dimension | `480px` | 1 | height | 551 |
| dimension | `4rem` | 1 | grid-template-columns | 1053 |
| dimension | `5px` | 1 | text-underline-offset | 1309 |
| dimension | `64rem` | 1 | max-width | 480 |
| dimension | `920px` | 1 | max-width | 1345 |
| dimension | `960px` | 1 | width | 898 |
| dimension | `96px` | 1 | font-size | 472 |
| dimension | `9px` | 1 | font | 557 |
| fontWeight | `700` | 19 | font-weight | 376, 574, 593, 596, 857, 912, 942, 1037 … |
| fontWeight | `900` | 8 | font-weight | 355, 357, 491, 605, 716, 734, 1265, 1316 |
| fontWeight | `800` | 3 | font-weight | 347, 359, 1074 |
