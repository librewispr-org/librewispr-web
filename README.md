# librewispr.org

The website of [LibreWispr](https://github.com/librewispr-org/librewispr-app), free software for dictation.

The front page is in this repository. The documentation is kept with the application, in its [`docs`](https://github.com/librewispr-org/librewispr-app/tree/next/docs) folder, and is built into the website from there. The result is a set of plain files: the pages load nothing from other servers and contain no analytics.

## Building

With [uv](https://docs.astral.sh/uv/) installed, and the application's source next to this folder:

```sh
APP=../librewispr-app uv run --no-project --with markdown-it-py --with fonttools --with brotli python build.py
```

Then open `build/index.html`. The build fails if a link or a picture is missing.

A change on `main` is published automatically. Changes in the documentation appear within a day.

## JavaScript

All scripts are free software, are not minified, and carry the license markers that [GNU LibreJS](https://www.gnu.org/software/librejs/) looks for. They are listed on [librewispr.org/javascript.html](https://librewispr.org/javascript.html). The build fails if a script has no license marker, is missing from that list, comes from another server, or stands inside a page.

## License

LibreWispr is free software, released under the [GNU General Public License](LICENSE), version 3 or later.
