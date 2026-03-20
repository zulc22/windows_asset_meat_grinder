This contains a JavaScript program, and a Python-equivalent program
that extract all resource icons and bitmaps from a VHD (or any other
format 7-Zip supports) full of Windows content.

Requirements:

    Linux?
        unless there are Windows ports of
        wrestool and fdupes, then maybe
        it'll all work

    JavaScript script
        BunJS

    Python script
        Python ~3.14 (its the only one I tested with)
        Command-line '7z' in PATH
            or 7za

    Common
        wrestool
        fdupes

Run either 'extract' script with a command line argument providing
the source archive (or disk image) path.

It should create a 'binaries' directory containing every binary
found.

Then, use the 'scrape' script to run all the binaries through
wrestool to extract icons and bitmaps to an 'images' directory.