The page at rywong.com.

`index.html` is what runs. Its code is poured into the shape of the view on the page.
The plain version is `src/index.html`. After a change there, in `src`:

    pip install pillow numpy && npm i acorn terser
    python mask.py 250 1.42 && node pour.js index.html && mv out.html ../index.html

`pour.js` also checks that both versions are the same program.
