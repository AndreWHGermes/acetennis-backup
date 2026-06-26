const defaultConfig = require('@wordpress/scripts/config/webpack.config.js');
const path = require('path');

module.exports = {
    ...defaultConfig,
    entry: {
        'card/index': './src/card/index.js',
        'slider/index': './src/slider/index.js',
        'tooltip/index': './src/tooltip/index.js',
    },
    output: {
        path: path.resolve(__dirname, 'build'),
        filename: '[name].js',
    },
};
