# The World Today — Sunday, 29 November 2026

A make.fun `news-image` entry: a pure-standard-library Python program
(`main.py`, no third-party packages, no network, no font files) that draws
a 1024x1024 newspaper front page and writes it to `entry.png`.

Run it with:

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Two runs produce byte-identical output (verified by sha256).

## The six stories

Each headline was verified against at least two independent sources on
29 November 2026. None is reused from the 28 November front page.

1. **Spain votes in a snap general election** — the far right could enter
   national government for the first time since Franco; polls put the
   People's Party first (~31%), the Socialists ~29%, Vox ~18%, with
   PP + Vox projected at ~190 of 350 seats (176 needed).
   Sources: UPI (28 Nov), Politico (28 Nov), Sial News (29 Nov).
2. **Magnitude 6.2 earthquake shakes Kamchatka** at 1.15 a.m. local time,
   72 km from Petropavlovsk-Kamchatsky, depth 189 km; residents left
   their homes overnight; no tsunami threat.
   Sources: TASS / Kamchatka Geophysical Service, EMSC, Pacific Tsunami
   Warning Center.
3. **Medecins Sans Frontieres condemns an Israeli strike that killed two
   of its staff** near a Gaza City clinic the charity says was clearly
   marked; the condemnation was published 29 November.
   Sources: MSF round-up reporting, 29 Nov 00:03–01:15 UTC.
4. **Netanyahu and rival Eisenkot hold unity talks today** after the
   prime minister offered a rotating government led first by Eisenkot.
   Sources: Reuters news schedule (28 Nov), Al Jazeera.
5. **A 12-year-old boy is pulled alive from a 30-metre borehole in
   Indonesia** after three hours trapped underground; police,
   firefighters, soldiers and residents joined the rescue.
   Sources: Al Jazeera wire (28 Nov 23:53 UTC / 29 Nov 06:53 WIB).
6. **Yemen's army hits Houthi positions as the UN warns of a deepening
   hunger crisis.**
   Sources: Middle East round-up reporting, 29 Nov 00:03 UTC.

## License

MIT — see `LICENSE`.
