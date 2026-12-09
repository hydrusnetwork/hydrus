---
title: Client API
---

# Client API

The hydrus client has an API so you can access many of its functions with external programs. Like the rest of hydrus, it is a mish-mash of ideas, a little rickety in places, and sometimes not user friendly.

## Enabling the API

By default, the Client API is not turned on. Go to `services->edit` and give it a port to get it started. I recommend you not allow non-local connections (i.e. only requests from the same computer will work) to start with.

The Client API should start immediately. It will only be active while the client is open. To test it is running all correct (and assuming you used the default port of 45869), try loading this:

[`http://127.0.0.1:45869`](http://127.0.0.1:45869)

You should get a welcome page. By default, the Client API is HTTP, which means it is ok for communication on the same computer or across your home network (e.g. your computer's web browser talking to your computer's hydrus), but not secure for open transmission across the internet (e.g. your phone to your home computer).

If you want to talk to your home computer across the internet, you will need to think carefully about the solution. Do not host the Client API on the open internet. I recommend setting up a service like tailscale, which wraps the whole thing in another layer of security and avoids hassles with https certificates and domains and so on. You can even keep the Client API only responding to local connections and use something like ssh forwarding across your tailscale VPN to make it all work. Plan what will work for you, and ask an AI for the technical help.

You can turn on HTTPS, but due to technical complexities it will give itself a self-signed 'certificate', so the security is good but imperfect, and whatever is talking to it (e.g. your web browser looking at [https://127.0.0.1:45869](https://127.0.0.1:45869)) may need to add an exception. If you understand the technical issues involved, you can replace the client.crt and client.key files in your 'db' directory with your own files and HTTPS hydrus should host with those.

Once the API is running, go to its entry in _services->review_. Each external program trying to access the API will need its own access key, which is the familiar 64-character hexadecimal used in many places in hydrus. You can enter the details manually from the `services->review` window and then copy/paste the key to your external program, or the program may have the ability to request its own access while a mini-dialog launched from the _services->review_ panel waits to catch the request.

## Tools created by hydrus users

_I do not make or contribute to these! I can guarantee nothing about them. Check them out before you install anything and use your common sense. If a repo has not been updated in many years, it may not work with the newest Client API. If a repo has recently been taken over by a weird new user or otherwise looks sketchy, be careful!_

### Browser Add-on

* [Hydrus Companion](https://gitgud.io/prkc/hydrus-companion): A Chrome/Firefox extension for hydrus that allows easy download queueing as you browse and advanced login support.

### Client Browsing

* [Hydrus Web](https://github.com/floogulinc/hydrus-web): A web client for hydrus with an advanced but also phone-friendly interface.
* [Hydrui](https://hydrui.dev) [(Repo)](https://github.com/hydrui/hydrui): A web client for hydrus with an interface similar to the regular client.
* [hyAway](https://hyaway.com/) [(Repo)](https://github.com/hyaway/hyaway): A web client for hydrus, including browsing your current session. Includes swipe archive/delete filtering.
* [hydit](https://github.com/BashCooler/hydit): An Android client for hydrus; lightweight, feature-rich.
* [aether](https://github.com/asadtoast/aether): An Android client for hydrus; strong feature support, including archive/delete and duplicate filtering.
* [kaimen](https://github.com/Dry-Leaf/kaimen): Filesystem plugin that shows hydrus searches in your file explorer using virtual FUSE mounts.
* [Hybooru](https://github.com/funmaker/Hybooru): A read-only booru-like web wrapper for hydrus.
* [Anime Boxes](https://www.animebox.es/): A booru browser, now supports adding your client as a 'Hydrus Server'.
* [LoliSnatcher](https://github.com/NO-ob/LoliSnatcher_Droid): A booru client for Android that can talk to hydrus.
* [Hyshare](https://github.com/floogulinc/hyshare): A way to share small galleries with friends--a replacement for the old 'local booru' system.
* [Hydra Vista](https://github.com/konkrotte/hydravista): A macOS client for hydrus.
* [FlipFlip](https://ififfy.github.io/flipflip/#/): An advanced slideshow interface, now supports hydrus as a source.
* [Hydrus Archive Delete](https://gitgud.io/koto/hydrus-archive-delete): Archive/Delete filter in your web browser.

### Advanced Downloading

* [hydownloader](https://gitgud.io/thatfuckingbird/hydownloader): Hydrus-like download system based on gallery-dl. It solves many advanced problems the native downloader cannot handle.

### AI integration

* [HydrusMCP](https://github.com/TheElo/HydrusMCPServer): Teaches an AI model how to interact with the Client API so you can task it to work with hydrus with natural language.

### Auto-taggers

* [HyVis](https://github.com/DraconicDragon/HyVis): Auto-tagger using a variety of HuggingFace models. Has a CLI and GUI.
* [wd-e621-hydrus-tagger (new)](https://github.com/micnorian14/wd-e621-hydrus-tagger): Newer fork of an AI tagger project for hydrus.
* [wd-e621-hydrus-tagger](https://github.com/Garbevoir/wd-e621-hydrus-tagger): Old system that supports more AI tagging and models than DeepDanbooru.
* [hydrus-dd](https://gitgud.io/koto/hydrus-dd): Old DeepDanbooru tagging for Hydrus.

### Misc

* [Hydrus Slideshow Frame](https://github.com/apampurin/hydrus-slideshow) ([opendesktop](https://www.opendesktop.org/p/2362439/)): KDE Plasma Widget slideshow photo frame.
* [Hydrus Video Deduplicator](https://github.com/hydrusvideodeduplicator/hydrus-video-deduplicator): Discovers duplicate videos in your client and queues them for the duplicate filter.
* [Hydrus Video Deduplicator with optimizations](https://github.com/micnorian14/hydrus-video-deduplicator): Fork of the above that works faster!
* [HydrusTools](https://github.com/GiovanH/HydrusTools): Toolkit for multiple kinds of metadata management and organisation.
* [tagrank](https://github.com/matjojo/tagrank): Shows you comparison images and cleverly ranks your favourite tag.
* [hyextract](https://github.com/floogulinc/hyextract): Extract archives from Hydrus and reimport with tags and URL associations.
* [Send to Hydrus](https://github.com/Wyrrrd/send-to-hydrus): Send URLs from your Android device to your client.
* [Iwara-Hydrus](https://github.com/GoAwayNow/Iwara-Hydrus): A userscript to simplify sending Iwara videos to Hydrus Network.
* [dolphin-hydrus-actions](https://gitgud.io/prkc/dolphin-hydrus-actions): Adds Hydrus right-click context menu actions to Dolphin file manager.
* [more projects on github](https://github.com/stars/hydrusnetwork/lists/hydrus-related-projects)

_If you create a tool that uses the Client API, let me know if/when you are willing to share it, and I'll add it here!_ 
