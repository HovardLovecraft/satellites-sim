# Satellites, explained with simulators

An interactive course that explains how satellites work to people with no background in space or
physics: why they don't fall, where they fly, what is inside them, and how they talk to us.

Each idea starts with an everyday picture and a simulator that you can play with in the browser.
Then come real numbers, and only at the end the formula.

The course is being written one lesson at a time. The home page shows which lessons are ready.

## How to run

You need Python 3.11 or newer. The first time, install the one package that the build uses:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Build the site:

```bash
.venv/bin/python tools/build.py
```

Then open `site/index.html` in your browser and choose a lesson. No server and no internet
connection are needed. After changing a lesson, build the site again and reload the page.
