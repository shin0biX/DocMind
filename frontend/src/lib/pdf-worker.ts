// pdf.js runs in its own worker, where the page's polyfills do not exist.
// Import the shims first, then boot the real pdf.js worker module.
import './polyfills';
import 'pdfjs-dist/build/pdf.worker.min.mjs';
