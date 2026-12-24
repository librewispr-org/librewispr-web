# The recording on the front page

`call-light.webm` and `call-dark.webm` show LibreWispr while it takes notes of a call. They are recordings of the actual programs:

- a private [Jitsi Meet](https://github.com/jitsi/docker-jitsi-meet) server (stable-11653) that can only be reached from the computer it runs on
- three participants and a viewer, each a Chromium of its own that joins the call
- a presentation in LibreOffice Impress, shared by one of the participants
- LibreWispr, which records the viewer's window, transcribes what the participants say, reads the slides and writes the notes

Everything runs on hidden displays and with a sound system of its own, so nothing appears on the desktop and nothing can be heard. Afterwards the recording is cut: most of the talking and the time that writing the notes takes are left out. The words, the slides and the notes are not changed.

The meeting was written for this purpose (`story.py`). Nobody in it is a real person.

## Making it again

You need Docker, LibreOffice, ffmpeg, cwebp, uv, and the application with its models for speech (Cohere Transcribe Nano) and for notes (Qwen 3.5 4B).

1. Set up [docker-jitsi-meet](https://jitsi.github.io/handbook/docs/devops-guide/devops-guide-docker/) for `http://localhost:8123`, bound to 127.0.0.1, with `ENABLE_P2P=0`, `ENABLE_PREJOIN_PAGE=0`, `JVB_PREFER_SCTP=1` and `JVB_DISABLE_STUN=1`. Copy `custom-config.js` into its `web` folder.
2. `./cameras.sh` cuts the camera pictures out of the films (see below).
3. `python say.py KOKORO_FOLDER` reads out the meeting, and `python slides.py` makes the presentation.
4. `APP=../../librewispr-app MODELS=~/.local/share/sotto/models LOOK=light VIEW_SIZE=2200x1560 ./on.sh film.py`, and once more with `LOOK=dark`. Restart the server in between, or it still shows the participants of the first call.
5. `python cut.py light` and `python cut.py dark`.

## Credits and license

- The participants are characters from two films by the Blender Foundation: Ellie and Rex from [Sprite Fright](https://commons.wikimedia.org/wiki/File:Sprite_Fright_-_Blender_Open_Movie-full_movie.webm) (CC BY 4.0), and Victor from [Cosmos Laundromat](https://commons.wikimedia.org/wiki/File:Cosmos_Laundromat_-_First_Cycle_-_Official_Blender_Foundation_release.webm) (CC BY-SA 3.0). A few seconds of each were cropped and are repeated.
- Their voices were made with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) (Apache License 2.0).
- Jitsi Meet is available under the Apache License 2.0.

The recordings and still pictures (`call-*.webm`, `call-*.webp`) are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The scripts are free software under the [GNU General Public License](../LICENSE), version 3 or later.
