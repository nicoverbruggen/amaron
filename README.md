# <img src="./icon.png" width=20px> Amaron

> [!NOTE]
> If you enjoy reading with Amaron, please **star the repository** so I know it is being used. You can also support my work with [a donation](https://nicoverbruggen.be/donate). **Thank you!**

**Amaron** is a wider variant of [Bitter](https://github.com/google/fonts/tree/main/ofl/bitter) with a little more breathing room between letters. It’s based on Sol Matas’s original design, with proportions closer to something like PMN Caecilia.

The original Bitter variable fonts are in the [source directory](./src), and are used as the basis for Amaron. Amaron's build script is also [included](./build.py), so the font is essentially reproducible, just like [Readerly](https://github.com/google/fonts/tree/main/ofl/bitter). This may be helpful should Bitter receive any updates in the future.

## Specimen

<img src="./specimen.svg" width="400" alt="Amaron type specimen">

## Reading sample

<img src="./sample.svg" width="600" alt="A book page set in Amaron">

## General changes

Amaron keeps Bitter’s beautiful slab serif outlines and the slant of its italic. The wider lowercase letters give words a more open shape.

Amaron’s regular and italic are a little heavier than Bitter’s. If you prefer Bitter’s original weight, choose **Amaron Text**. Both families share the same bold and bold italic, and you can install them together.

Some fixes are also included. For more information on what has changed, please consult the [changelog](./CHANGELOG.md).

## Building Amaron

### Automatic builds

The build embeds the version from [VERSION](./VERSION) in each font. Pushing a `v*` tag prepares a draft release with seven packages.

- **Amaron** for e-readers and desktops (TTF)
- **Amaron Text** for readers who prefer a lighter regular and italic (TTF)
- **Amaron R** for KOReader, with relaxed line spacing (TTF)
- **Amaron H** for Linux and Windows, with TrueType autohinting (TTF)
- **KF Amaron** for Kobo devices, processed with kobo-font-fix (TTF)
- **Amaron for CrossPoint Reader** at sizes 12, 14, 16 and 18 (cpfont)
- **Amaron webfonts** (WOFF2)

### Building locally

Run `./local-build.sh` with Podman or Docker. It uses a pinned fntbld container and generates the variants, specimens and icon. Run `./local-build.sh --help` for options.

To build just the two standard families, run `./build.sh` with CPython 3.14.6, `venv` and `pip`. Set `PYTHON` if your interpreter has a different name. The first run downloads the pinned fontTools wheel. The script writes four faces each to `out/ttf/` and `out/text/`.

Run `./scripts/release.sh` to build the release archives in `out/release/`. Pass a previous standard TTF directory to include a comparison with that build.

## License

Amaron and Amaron Text are available under the [SIL Open Font License 1.1](./LICENSE).

Amaron is a Reserved Font Name. Modified versions of either family must use a primary font name that does not contain “Amaron” unless Nico Verbruggen gives explicit written permission.
