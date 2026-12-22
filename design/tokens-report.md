# Token report: theme.css

## Defined values

Every token starts as primitive. Accept or refuse each proposed semantic name by hand.

| Name | Set | Type | Value | Proposed semantic name |
|---|---|---|---|---|
| `--orange` | light | color | `#FF5A1F` | color.fill.orange |
| `--on-orange` | light | color | `#161614` | color.text.on-orange |
| `--ground` | light | color | `#EFECE3` | color.background.ground |
| `--ink` | light | color | `#161614` | color.border.ink |
| `--quiet` | light | color | `#5E5B53` | color.text.quiet |
| `--hi-fg` | light | color | `#161614` | color.text.hi-fg |
| `--hi-bg` | light | color | `#FF5A1F` | color.background.hi-bg |
| `--stamp-fg` | light | color | `#161614` | color.stroke.stamp-fg |
| `--stamp-bg` | light | color | `#FF5A1F` | color.fill.stamp-bg |
| `--x-edge` | light | color | `#161614` | color.stroke.x-edge |
| `--topo-a` | light | number | `.5` | number.opacity.topo-a |
| `--topo-ai` | light | number | `.9` | number.opacity.topo-ai |
| `--sans` | light | fontFamily | `"Archivo", "Arial Narrow", Arial, sans-serif` | fontFamily.font.sans |
| `--mono` | light | fontFamily | `"Space Mono", ui-monospace, Menlo, Consolas, monospace` | fontFamily.font.mono |
| `--band-rule` | light | dimension | `3px` | dimension.border.band-rule |
| `--row-rule` | light | dimension | `1.5px` | dimension.border.row-rule |
| `--pad` | light | dimension | `14px` | dimension.space.pad |
| `--wrap` | light | dimension | `1440px` | - |
| `--gut` | light | string | `max(0px, (100vw - var(--wrap)) / 2)` | string.space.gut |
| `--edge` | light | string | `calc(var(--pad) + var(--gut))` | string.space.edge |
| `--s1` | light | dimension | `4px` | dimension.space.s1 |
| `--s2` | light | dimension | `8px` | dimension.space.s2 |
| `--s3` | light | dimension | `12px` | dimension.space.s3 |
| `--s4` | light | dimension | `16px` | dimension.space.s4 |
| `--s5` | light | dimension | `24px` | dimension.space.s5 |
| `--s6` | light | dimension | `32px` | dimension.space.s6 |
| `--s7` | light | dimension | `48px` | dimension.column-gap.s7 |
| `--bar-h` | light | string | `clamp(44px, 40px + .6vw, 56px)` | string.min-height.bar-h |
| `--rh-gap` | light | dimension | `var(--s4)` | dimension.space.rh-gap |
| `--rh-row` | light | dimension | `var(--s4)` | dimension.space.rh-row |
| `--rh-head` | light | dimension | `var(--s5)` | dimension.space.rh-head |
| `--rh-cell` | light | dimension | `var(--s4)` | dimension.space.rh-cell |
| `--lh-label` | light | number | `1.6` | number.line-height.lh-label |
| `--measure` | light | string | `30em` | string.max-width.measure |
| `--t-body` | light | string | `clamp(17px, 15.6px + .22vw, 20px)` | string.font.t-body |
| `--t-small` | light | string | `clamp(15px, 14px + .2vw, 18px)` | string.font.t-small |
| `--t-lead` | light | string | `clamp(19px, 16.6px + .5vw, 27px)` | string.font.t-lead |
| `--t-label` | light | string | `clamp(11px, 10.2px + .11vw, 13px)` | string.font.t-label |
| `--t-h3` | light | string | `clamp(28px, 22px + 1.1vw, 48px)` | string.font.t-h3 |
| `--shot` | light | string | `min(68vw, 260px)` | string.width.shot |
| `--topo-grow` | light | number | `.06` | number.transform.topo-grow |
| `--topo-breath` | light | duration | `8s` | duration.animation.topo-breath |
| `--ground` | dark | color | `#131311` | color.background.ground |
| `--ink` | dark | color | `#ECE8DE` | color.border.ink |
| `--quiet` | dark | color | `#9A968B` | color.text.quiet |
| `--hi-fg` | dark | color | `#FF5A1F` | color.text.hi-fg |
| `--hi-bg` | dark | color | `transparent` | color.background.hi-bg |
| `--stamp-fg` | dark | color | `#FF5A1F` | color.stroke.stamp-fg |
| `--stamp-bg` | dark | color | `transparent` | color.fill.stamp-bg |
| `--x-edge` | dark | color | `#131311` | color.stroke.x-edge |
| `--topo-a` | dark | number | `.45` | number.opacity.topo-a |
| `--topo-ai` | dark | number | `.85` | number.opacity.topo-ai |
| `--ground` | dark | color | `#131311` | color.background.ground |
| `--ink` | dark | color | `#ECE8DE` | color.border.ink |
| `--quiet` | dark | color | `#9A968B` | color.text.quiet |
| `--hi-fg` | dark | color | `#FF5A1F` | color.text.hi-fg |
| `--hi-bg` | dark | color | `transparent` | color.background.hi-bg |
| `--stamp-fg` | dark | color | `#FF5A1F` | color.stroke.stamp-fg |
| `--stamp-bg` | dark | color | `transparent` | color.fill.stamp-bg |
| `--x-edge` | dark | color | `#131311` | color.stroke.x-edge |
| `--topo-a` | dark | number | `.45` | number.opacity.topo-a |
| `--topo-ai` | dark | number | `.85` | number.opacity.topo-ai |
| `--pad` | min-width-560px | dimension | `24px` | dimension.space.pad |
| `--pad` | min-width-768px | dimension | `32px` | dimension.space.pad |
| `--pad` | min-width-1024px | dimension | `40px` | dimension.space.pad |
| `--shot` | min-width-1024px | string | `280px` | string.width.shot |
| `--rail` | min-width-1024px | string | `calc((min(100vw, var(--wrap)) - 2 * var(--pad)) / 4)` | string.grid-template-columns.rail |
| `--pad` | min-width-1440px | dimension | `56px` | dimension.space.pad |
| `--shot` | min-width-1440px | string | `300px` | string.width.shot |
| `--pad` | min-width-1920px | dimension | `64px` | dimension.space.pad |
| `--wrap` | min-width-1920px | dimension | `1680px` | - |
| `--shot` | min-width-1920px | string | `320px` | string.width.shot |
| `--lab` | topo-n | number | `1.25` | number.scale.lab |
| `--lab` | topo-w | number | `1.95` | number.scale.lab |
| `--lab` | min-width-460px-topo-n | number | `1.1` | number.scale.lab |
| `--lab` | min-width-560px-topo-n | number | `.9` | number.scale.lab |
| `--lab` | min-width-1024px-topo-w | number | `1.45` | number.scale.lab |
| `--lab` | min-width-1280px-topo-w | number | `1.15` | number.scale.lab |
| `--lab` | min-width-1440px-topo-w | number | `1.05` | number.scale.lab |
| `--lab` | min-width-1920px-topo-w | number | `.8` | number.scale.lab |
| `--topo-grow` | topo-g0 | number | `0` | number.transform.topo-grow |
| `--topo-grow` | topo-g20 | number | `.02` | number.transform.topo-grow |
| `--topo-grow` | topo-g25 | number | `.025` | number.transform.topo-grow |
| `--topo-grow` | topo-g30 | number | `.03` | number.transform.topo-grow |
| `--topo-grow` | topo-g35 | number | `.035` | number.transform.topo-grow |
| `--topo-grow` | topo-g40 | number | `.04` | number.transform.topo-grow |
| `--topo-grow` | topo-g45 | number | `.045` | number.transform.topo-grow |
| `--topo-grow` | topo-g50 | number | `.05` | number.transform.topo-grow |
| `--topo-grow` | topo-g55 | number | `.055` | number.transform.topo-grow |
| `--topo-grow` | topo-g60 | number | `.06` | number.transform.topo-grow |
| `--sq-top` | min-width-768px-project | alias | `var(--s2)` | alias.space.sq-top |
| `--sq-gap` | min-width-768px-project | alias | `var(--s2)` | alias.space.sq-gap |
| `--sq-gap` | container-min-width-248px-project-a-project-row | alias | `var(--rh-gap)` | alias.space.sq-gap |
| `--sq-top` | container-min-width-276px-project-a-project-row | alias | `var(--rh-gap)` | alias.space.sq-top |
| `--rh-cell` | max-width-767px | dimension | `var(--s3)` | dimension.space.rh-cell |
| `--ground` | print | color | `#EFECE3` | color.background.ground |
| `--ink` | print | color | `#161614` | color.border.ink |
| `--quiet` | print | color | `#5E5B53` | color.text.quiet |
| `--hi-fg` | print | color | `#161614` | color.text.hi-fg |
| `--hi-bg` | print | color | `#FF5A1F` | color.background.hi-bg |
| `--stamp-fg` | print | color | `#161614` | color.stroke.stamp-fg |
| `--stamp-bg` | print | color | `#FF5A1F` | color.fill.stamp-bg |
| `--x-edge` | print | color | `#161614` | color.stroke.x-edge |
| `--pad` | print | dimension | `0px` | dimension.space.pad |
| `--gut` | print | string | `0px` | string.space.gut |

## Hard-coded values that match no token

56 distinct values.

| Type | Value | Count | Properties | Lines |
|---|---|---|---|---|
| dimension | `11px` | 14 | font-size, font | 376, 557, 598, 673, 737, 868, 1177, 1178 … |
| dimension | `2px` | 14 | outline-offset, outline, padding, margin-bottom, margin-right, stroke-width | 211, 451, 457, 487, 613, 1035, 1122, 1143 … |
| dimension | `120px` | 8 | font-size, width, height | 366, 763, 763, 935, 935, 1206, 1206, 1410 |
| dimension | `17px` | 8 | font, font-size | 747, 764, 766, 848, 1031, 1043, 1121, 1124 |
| dimension | `20px` | 8 | font-size, font | 328, 367, 747, 770, 865, 1055, 1277, 1416 |
| dimension | `30px` | 8 | font-size, font | 325, 485, 612, 617, 1274, 1333, 1368, 1416 |
| dimension | `13px` | 7 | font-size, font | 813, 955, 1043, 1055, 1121, 1124, 1210 |
| dimension | `1px` | 7 | width, height, border-bottom-width | 1139, 1139, 1314, 1314, 1349, 1349, 1481 |
| dimension | `22px` | 7 | font, font-size | 485, 525, 612, 1031, 1216, 1219, 1274 |
| dimension | `44px` | 7 | padding-right, font-size, margin, margin-right | 483, 488, 516, 517, 762, 770, 979 |
| dimension | `6px` | 6 | padding, margin-bottom, margin-top | 264, 453, 453, 486, 614, 1276 |
| dimension | `15px` | 5 | font-size | 779, 850, 871, 955, 1031 |
| dimension | `-3px` | 3 | outline-offset | 807, 1012, 1109 |
| dimension | `10px` | 3 | padding, font-size | 609, 921, 1219 |
| dimension | `112px` | 3 | font-size | 488, 762, 933 |
| dimension | `18px` | 3 | font-size, font | 955, 1033, 1267 |
| dimension | `19px` | 3 | font-size | 930, 1333, 1368 |
| dimension | `26px` | 3 | font-size | 329, 498, 770 |
| dimension | `9rem` | 3 | grid-template-columns | 655, 665, 998 |
| dimension | `-2px` | 2 | margin-left, margin-right | 1458, 1458 |
| dimension | `.75px` | 2 | border-top-width | 1490, 1498 |
| dimension | `11rem` | 2 | grid-template-columns | 669, 1419 |
| dimension | `1200px` | 2 | width | 1113, 1119 |
| dimension | `128px` | 2 | font-size | 617, 979 |
| dimension | `160px` | 2 | width, height | 962, 962 |
| dimension | `240px` | 2 | width | 944, 960 |
| dimension | `28px` | 2 | min-height, font | 265, 747 |
| dimension | `48rem` | 2 | min-width | 1302, 1337 |
| dimension | `52px` | 2 | min-width, font | 264, 485 |
| dimension | `-1px` | 1 | margin-right | 1460 |
| dimension | `-4px` | 1 | margin | 300 |
| dimension | `12rem` | 1 | grid-template-columns | 1422 |
| dimension | `140px` | 1 | font-size | 1261 |
| dimension | `15rem` | 1 | grid-template-columns | 1006 |
| dimension | `168px` | 1 | font-size | 231 |
| dimension | `18rem` | 1 | min-width | 1429 |
| dimension | `200px` | 1 | width | 808 |
| dimension | `260px` | 1 | font-size | 366 |
| dimension | `30rem` | 1 | min-width | 1124 |
| dimension | `32rem` | 1 | max-width | 285 |
| dimension | `346px` | 1 | width | 970 |
| dimension | `34px` | 1 | font-size | 1277 |
| dimension | `36px` | 1 | font-size | 1219 |
| dimension | `42px` | 1 | font-size | 937 |
| dimension | `480px` | 1 | height | 426 |
| dimension | `4rem` | 1 | grid-template-columns | 993 |
| dimension | `5px` | 1 | text-underline-offset | 1259 |
| dimension | `64rem` | 1 | max-width | 355 |
| dimension | `9.2px` | 1 | font | 1209 |
| dimension | `920px` | 1 | max-width | 1295 |
| dimension | `960px` | 1 | width | 809 |
| dimension | `96px` | 1 | font-size | 347 |
| dimension | `9px` | 1 | font | 432 |
| fontWeight | `700` | 19 | font-weight | 251, 457, 486, 489, 758, 823, 858, 977 … |
| fontWeight | `900` | 8 | font-weight | 230, 232, 366, 498, 612, 630, 1215, 1266 |
| fontWeight | `800` | 3 | font-weight | 222, 234, 1014 |
