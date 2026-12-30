# Disc 1 intro fix · v0.5.5

One console report describes missing music during the intro and a freeze before the menu. The Japanese original works on that setup. Loader model, firmware, image format, cable and results with earlier English patches are unknown.

## What the layout test changes

The v0.5.4 DCP rebuild and the local v0.5.4 development image have identical game files and VGA support. The DCP patcher repacks the filesystem. The local builder preserves the positions of every retail file except the expanded executable. The relevant start sectors on Disc 1 are below.

| File | Japanese original | Published DCP to GDI | Layout test |
| --- | ---: | ---: | ---: |
| MANATEE.DRV | 119707 | 548274 | 119707 |
| ET1.AFS | 119725 | 502297 | 119725 |
| SE.ACX | 545025 | 548292 | 545025 |
| 1ST_READ.BIN | 548473 | 548412 | 46000 |

The reconstructed v0.5.4 GDI matches the published validation hashes. MANATEE.DRV, SE.ACX and the ADX data in ET1 entries 39, 42, 52 and 54 match the original byte for byte. ET1.AFS also contains translated graphics. The whole archive therefore differs.

The [diagnostic prerelease](https://github.com/retro-trans/es/releases/tag/v0.5.5-test.1) uses xdelta3 directly on Disc 1 MODE1/2352 Track 3. Select the patch by the input SHA-256 below. A matching clean GDI track works without a CUE. The upgrade patch accepts the exact GDI output of the v0.5.4 DCP. Both patches decode to the same track. The tester confirmed that the layout fix worked on their console. The exact cause of the original failure remains unconfirmed.

Copy the entire GDI folder to a new location and keep a VMU backup. Decode the chosen patch to a new file. Verify the output hash and replace only the copied third track, keeping its filename as listed in the GDI descriptor. Use a standalone third track with zero file offset. Keep the original descriptor and companion tracks together. For a clean CUE/BIN set, replace only Track 3 in a copy of that set. Avoid converting or repacking the result because that can change the layout being tested.

The [stable v0.5.5 release](https://github.com/retro-trans/es/releases/tag/v0.5.5) produces this exact Disc 1 track and preserves the retail archive positions on Discs 2 and 3. Select each Track 3 BIN directly in Automatic. Selecting a descriptor can offer the previous DCP release. See [installation instructions](../README.md#apply).

| Track 3, 1,185,760,800 bytes each | SHA-256 |
| --- | --- |
| Japanese V1.001 input | `e1fc0d1fb0ed3a1acc7ef3ded38693567ea4f6ac3e3dcaa6a3a796094db0a142` |
| Published v0.5.4 GDI | `edaf6dbde4e20c7eda9666d2dcf7afcb15a4de7ecc86369979d8d3bd686c4318` |
| Layout test | `74754fbbbf9a0c32d656438f42c34bfec200bf0687fb103b6cfd853848f76c5a` |

## Checks on the published image

Applied the Disc 1 full patches with Retro Trans v0.5.29. Both the v0.5.2 and v0.5.4 GDIs matched their release validation files. Their ISO directory entries have the same file sizes and sectors. Both have identical ET1.AFS, MANATEE.DRV and SE.ACX.

Cold booted the published v0.5.4 GDI in silent headless Flycast with a copy of the same A1 VMU as the Japanese control. At 13,800 vertical blanks, both reached the red title. Holding Start for five ticks and advancing 390 more displayed the English menu. The decoder position at `0x8cf6491c` matched the Japanese original at 4,800, 10,700 and 13,800 vertical blanks. The total sample count at `0x8cf6492c` switched from `0x16b000` during the prologue to `0x3c85c7` by the title. These checks measure decoder progress. The silent emulator cannot establish audible output on hardware.

Decoded the xdelta from the test ZIP against the verified Japanese Track 3, paired it with the published GDI descriptor and first two tracks, and repeated the same Flycast test. All six screenshots matched the published GDI, including the menu after Start. All sampled decoder positions matched as well.

## Retest

Cold boot with the same VMU, loader and video settings. Let the full intro run. Record when sound starts, the last visible screen and whether Start opens the menu. Then repeat with an intro skip. Please include the loader, firmware, cable, disc and Track 3 hash when reporting results. Disc changes and console playback on Discs 2 and 3 still need testing.
