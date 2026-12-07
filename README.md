# Fern Coast

A base16 colour scheme and a wallpaper, derived from the same palette: mint light
on near-black water, with a salmon accent for the thing that needs attention.

![swatch](swatch.png)

## The palette

| slot | role | hex | notes |
|---|---|---|---|
| base00 | background | `#03070a` | night sky, darkest surface |
| base01 | panels | `#051015` | status bars, sidebars |
| base02 | selection | `#0a2126` | popups, selection |
| base03 | comments | `#406a63` | deliberately dim — see the exception below |
| base04 | dim foreground | `#79a9a4` | secondary text |
| base05 | foreground | `#c6fced` | mint — the identity colour |
| base06 | bright foreground | `#e2fff9` | rarely used |
| base07 | lightest | `#f2fffd` | almost never used on a dark scheme |
| base08 | red / attention | `#ff7f7f` | salmon — the identity accent |
| base09 | orange | `#ffa87f` | constants, integers |
| base0A | yellow | `#f2d98a` | classes, headings |
| base0B | green | `#8fe0b4` | strings |
| base0C | cyan | `#7fd6d0` | escapes, regex |
| base0D | blue | `#8fb8f0` | functions |
| base0E | purple | `#c6a8f0` | keywords |
| base0F | brown | `#c08560` | deprecated, embedded |

Every accent clears WCAG AA (4.5:1) on all three surfaces — base00, base01 and
base02 — except `base03`, which is the comment tone and is intentionally below
it (3.33 / 3.17 / 2.75). Comments are meant to recede; pushing them to AA would
put them within reach of the foreground and flatten the ladder. This is the
convention nearly every base16 scheme follows, stated here rather than hidden.

The table above is not hand-typed. `scripts/check_contrast.py` recomputes every
ratio from `scheme/fern-coast.yaml` and fails CI if the numbers here, the quoted
base03 values, the site's swatch strip, or its `--ink` / `--accent` / `--ground`
variables drift from the scheme. Run it locally with `python3
scripts/check_contrast.py`.

## Install

The scheme is the [Tinted Theming](https://github.com/tinted-theming) base16 spec,
so anything in that ecosystem can consume it:

```bash
git clone https://github.com/tinted-theming/base16-schemes /tmp/base16-schemes
cp scheme/fern-coast.yaml /tmp/base16-schemes/
# then use your builder of choice, e.g.
base16-builder --scheme scheme/fern-coast.yaml --template alacritty
```

Per-app quick start:

- **alacritty** — import a generated theme file; do not use the base16-shell
  script, since alacritty sets palette entries but cannot query or reset them
  (the palette sticks until the terminal closes).
- **vim/neovim** — any base16 plugin pointed at `fern-coast`.
- **tmux, fzf, bat, delta, zathura, GTK, VS Code** — all have generators in the
  Tinted Theming templates.

## Wallpapers

Two files, free, personal use:

| file | size |
|---|---|
| `wallpapers/fern-coast-last-light-4k.png` | 3840 × 2160 |
| `wallpapers/fern-coast-last-light-phone.png` | 1440 × 3120 |

The full set — ten designs in four palettes, at 4K, phone and 300 dpi print — is
the pack: **https://ferncoast.dev**. It is not on sale yet; when the shop opens,
the link lands on the site's pack card and here.

## How the art is made

Original vector artwork, drawn in code and rendered at each resolution rather
than upscaled. No stock images, no third-party assets, no generative model —
so there is no AI disclosure attached to it anywhere, and no model licence to
check before you use it.

## Licence

- Scheme (`scheme/`, this README): MIT — see `LICENSE`.
- Wallpapers (`wallpapers/`): free for personal use on any device you own.
  Redistribution, resale or merchandise needs permission. The paid pack has its
  own licence.
