---
title: External Programs
---

!!! warning "Notice"
    This system is still under construction, and this help page should not be considered complete. The exe manager is likely to get some more features, and it will soon plug into the URL Classes system for custom URL downloads.

## other programs { id="intro" }

There are times when hydrus wants to communicate with other programs. It might want to say "Open this Ebook" to a specialised document viewer or "Open this URL" to a web browser, or maybe something more sophisticated like "Tell me which tags this image should have".

There are a handful of default ways hydrus can do this, but these program calls are also highly user-customisable under `options->external programs`.

## the executable manager

[![](images/executable_manager_options_page.png)](images/executable_manager_options_page.png)

There are several "types" of call that hydrus understands:

- "Send single file" sends a file or file identifier and expects no response.
- "Send single URL" sends an URL and expects no response.
- "Get metadata for a single file" sends a file or file identifier and receives metadata such as tags or URLs.
- _"Download URL" sends an URL and a temporary file/dir and expects the program to download the URL's file content and place it in the temporary location._

Places in the program that fit one of those shapes can consult the appropriate list of executables to provide options on what to do. For instance, the "Open file externally" command expects to send a file (usually a file path) and receive nothing back. The settings under `options->open externally` use the 'send single file/URL' executable calls you define under `options->external programs`. The settings under `options->tag suggestions` use the 'get metadata for single file' calls.

The important part here is that Hydrus doesn't care about how the job is done--all it needs to be told is "if you send (these parameters) to (this program), you get (this stuff back)". It lets us add complicated new features easily.

Let's look at a simple "send single file" example.

## open file externally

Firefox can open all sorts of files. If you have firefox, try opening up a terminal or command-line and type `firefox "%path%"`, where `%path%` is either `/path/to/an/image.jpeg` or `C:\path\to\an\image.jpeg`, depending on your system. The command should return instantly, and firefox will appear, showing the image.

You should have a 'firefox (file path)' entry in your defaults. Check it out:

[![](images/executable_manager_call_edit_page.png)](images/executable_manager_call_edit_page.png)

This command teaches hydrus how to launch `firefox %path%`. Look at the left pane, from top to bottom:

### Job type

The job type is set as 'send single file'. This tells hydrus that this firefox call is something that fits into 'open file externally' jobs.

### External Call

Since we are launching a local process, we are set to 'local process call'.

### Input Parameters

Hydrus can provide multiple ways of referring to the file that is being 'sent'. We want the file path, so we have checked that and we have set that file path to have a token name of `%path%`. You can use any token you like, so if your executable uses percent signs for its own static parameters and putting `%path%` in there would be confusing, feel free to change it to `FILE_PATH` or `||||PATH||||` or whatever works for you.

You can select multiple input parameters, if you need them. If you are building up a database of file information, you might want to track both file hash and id, for instance, and maybe do processing on the actual file path too.

### Command Template

Hit the edit button to see how this works:

[![](images/executable_manager_command_template_simple.png)](images/executable_manager_command_template_simple.png)

When the call is made, any parameter that includes our magic `%path%` token will have that token replaced with the actual file path. You can embed the token in a longer string, like `-o{%path%}`, and it all works.

!!! info "Quotes"
    If you use a bare path as a parameter--which here would be just `%path%`--then in the terminal we might be careful to type `firefox "%path%"` to wrap whitespace and not break things. **You do not have to do that here, and in fact it is important not to add those quotes when they are not needed.** You only need to use quotes here if it is definitely asked for (and usually _inside_ a parameter, let's say for a parameter like `-profile="My Special Profile"`).

If your call includes multiple parameters, you add multiple, like this:

[![](images/executable_manager_command_template_multiple.png)](images/executable_manager_command_template_multiple.png)

If the call uses two-part arguments that use an equals sign, like `-k=32`, consider that one parameter. Some executables will accept that as `-k 32` too. If you are adding two-part parameters that have whitespace between them, you probably want to pipe this here as two separate parameters. Any time you have legit whitespace, consider that a parameter break.

If you have a complicated executable to call that has dozens of difficult parameters, just roll it into a little .sh or .py script that takes the %path% and invoke that from hydrus instead.

!!! info "PATH"
    If you do not know what the PATH is, ask a chatbot!
    
    Hydrus's PATH is what you launch it with, usually plus its base and bin dir. Maybe a bit more if you use a built release.
    
    If the executable you want to call is not on your PATH, you need to declare the entire executable file path, something like `/home/me/my_project/cool_program` or `C:\stuff\bins\cool_program.exe`. A specific path is obviously less portable than a name, so think about this if you want to share your executable definition.

### Extra Options

For 'open externally', we are not listening for a response, and the media viewer called might stay open for a long time, even longer than hydrus stays alive. We do not want hydrus to set a timeout here. Any command that gives a response _should_ have a reasonable timeout.

### Parsing a Response

The 'get metadata for a single file' job expects the executable to return data, either on stdout or stderr. You can then parse that response (JSON or HTML), just like a downloader might parse a response from the internet. It all uses the same tech, so if you know the downloader, you know this. There's more help on parsing [here](downloader_parsers.md).

The result from the last test call will be piped to the parsing UI as example test data, so make sure you do a call before you try editing the content parsers.

Most of the time you will just want one type of metadata, but if your exe delivers a very rich document--or even an entire webpage--you can parse many things, and the call might be useful in several places in the program. Here's an example I used in testing that parses a bunch of stuff:

[![](images/executable_manager_parsing.png)](images/executable_manager_parsing.png)

It doesn't matter if a call you make parses more types of data than is needed--hydrus knows how to select just what it wants. The tag suggestions system also shows the user other metadata that was parsed with the given tags, so if there is something like an easily accessible URL, you might like to try and parse that in case the user wants to see it.

### sharing and security

!!! danger "AYY LMAO"
    Do not skip this part!

Like many other user-configurable hydrus systems, these exe definitions are easily shared via JSON or PNG files. A complicated solution may well be 'here is a callable definition, and here is a .sh script that you need to point it at'. This portability allows cool solutions to spread around.

However, taking an instruction for "run this program on your machine" from another person across the internet is something to be cautious about. You might not notice if he gives you a command that does something neat but then, with some clever quiet trick--let's say the exe offers a "once job complete, call this second thing" parameter--also tries to execute something bad (e.g. steal your passwords and upload them to his server).

THEREFORE, if you import an exe definition from someone else, load up its edit panel and just give it the once over. If it is nice and simple, something like `program -open %path%`, then all is well. If it tucks multiple kilobytes of obfuscated bash scripting into a parameter, delete that call! Do not run a test on it!

Similarly, if the call uses a network operation like `curl` or `wget`--are you sure that is what you wanted?

And, similarly, if he gives you a trust_me.py script for the call to actually invoke, give it a quick look. If it isn't clear what it is doing, _do not run it_!

### Testing

Once you are set up, look at the testing panel on the right. Put in a valid value for each input parameter you have set up, e.g. an actual URL, and then click test, and the job will fire for real. If everything is good, your program should do its thing.

!!! info "Flatpak/Sandboxing"
    If hydrus is aggressively sandboxed/bubblewrapped, it may not see the exe/script being called. Similarly, if the _exe_ is sandboxed, it may not see a path that hydrus gives it. Consider this carefully--you might need to, say, install Flatseal and add your hydrus file storage dir to your program's viewable directories.
