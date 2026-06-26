const sass = require('sass');
const fs = require('fs');
const path = require('path');

const blocks = ['card', 'slider', 'tooltip'];
const srcDir = path.resolve(__dirname, 'src');
const buildDir = path.resolve(__dirname, 'build');

// Ensure build directories exist
blocks.forEach((block) => {
    fs.mkdirSync(path.join(buildDir, block), { recursive: true });
});

// Copy JS files (no build needed - pure globals)
function copyJS() {
    for (const block of blocks) {
        const src = path.join(srcDir, block, 'index.js');
        if (fs.existsSync(src)) {
            fs.copyFileSync(src, path.join(buildDir, block, 'index.js'));
            console.log('  JS  ' + block + '/index.js');
        }
    }
}

// Build SCSS with sass
function buildCSS() {
    for (const block of blocks) {
        const scssDir = path.join(srcDir, block);
        const buildBlockDir = path.join(buildDir, block);

        const styleScss = path.join(scssDir, 'style.scss');
        if (fs.existsSync(styleScss)) {
            try {
                const result = sass.compile(styleScss, { style: 'compressed' });
                fs.writeFileSync(path.join(buildBlockDir, 'style-index.css'), result.css);
                console.log('  CSS ' + block + '/style-index.css');
            } catch (err) {
                console.error('  CSS ERROR ' + block + '/style.scss:', err.message);
            }
        }
    }
}

console.log('Building BM Blocks...');
copyJS();
buildCSS();
console.log('Done!');
