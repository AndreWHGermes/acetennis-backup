const express = require('express');
const cookieParser = require('cookie-parser');
const multer = require('multer');
const crypto = require('crypto');
const fs = require('fs').promises;
const fsSync = require('fs');
const path = require('path');
const { exec, spawn } = require('child_process');
const util = require('util');
const { createProxyMiddleware } = require('http-proxy-middleware');
const execPromise = util.promisify(exec);

const app = express();
const PORT = 8090;
const DECAP_PORT = 8091;
const CONTENT_DIR = '/opt/data/robotdog/content';
const PAGES_DIR = path.join(CONTENT_DIR, 'pages');
const BLOG_DIR = path.join(CONTENT_DIR, 'blog');
const IMAGES_DIR = path.join(CONTENT_DIR, 'images');
const BUILD_SCRIPT = '/opt/data/robotdog/build.py';
const DEPLOY_HOST = 'root@172.17.0.1';
const DEPLOY_PATH = '/var/www/robotdog/';

const sessions = new Map();

// Middleware
app.use(express.json());
app.use(cookieParser());

// Serve static files (existing dashboard + Decap CMS admin)
app.use(express.static(path.join(__dirname, 'public')));
app.use('/admin', express.static(path.join(__dirname, 'public/admin')));
// Serve Decap CMS dist files for chunk loading
app.use('/admin/dist', express.static(path.join(__dirname, 'node_modules', 'decap-cms', 'dist')));

// Proxy /api/v1 requests to decap-server (handles file CRUD via local filesystem)
app.use('/api/v1', createProxyMiddleware({
  target: `http://localhost:${DECAP_PORT}`,
  changeOrigin: true,
  onError: (err, req, res) => {
    console.error('Proxy error:', err.message);
    // Fallback: try to restart decap-server
    res.status(502).json({ error: 'Decap proxy unavailable' });
  }
}));

// Serve uploaded images via /images URL path
app.use('/images', express.static(IMAGES_DIR));

// Multer config for image upload
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, IMAGES_DIR);
  },
  filename: (req, file, cb) => {
    const ext = path.extname(file.originalname);
    const name = crypto.randomUUID() + ext;
    cb(null, name);
  }
});
const upload = multer({ 
  storage,
  fileFilter: (req, file, cb) => {
    const allowed = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg'];
    const ext = path.extname(file.originalname).toLowerCase();
    if (allowed.includes(ext)) {
      cb(null, true);
    } else {
      cb(new Error('Invalid file type'));
    }
  },
  limits: { fileSize: 10 * 1024 * 1024 } // 10MB
});

// Ensure images directory exists
if (!fsSync.existsSync(IMAGES_DIR)) {
  fsSync.mkdirSync(IMAGES_DIR, { recursive: true });
}

// Auth middleware
function authMiddleware(req, res, next) {
  const token = req.cookies?.session_token;
  if (!token || !sessions.has(token)) {
    return res.status(401).json({ error: 'Unauthorized' });
  }
  req.session = sessions.get(token);
  next();
}

// Login
app.post('/api/login', (req, res) => {
  const { login, password } = req.body;
  if (login === '1' && password === '1') {
    const token = crypto.randomUUID();
    sessions.set(token, { login, createdAt: Date.now() });
    res.cookie('session_token', token, { 
      httpOnly: true, 
      maxAge: 24 * 60 * 60 * 1000,
      sameSite: 'lax'
    });
    return res.json({ success: true, token });
  }
  res.status(401).json({ error: 'Invalid credentials' });
});

// Logout
app.post('/api/logout', authMiddleware, (req, res) => {
  const token = req.cookies?.session_token;
  sessions.delete(token);
  res.clearCookie('session_token');
  res.json({ success: true });
});

// Get pages list
app.get('/api/pages', authMiddleware, async (req, res) => {
  try {
    const pages = [];
    
    // Helper to read md files recursively
    async function readMdFiles(dir, type) {
      const result = [];
      async function walk(dirPath, relPrefix) {
        let entries;
        try {
          entries = await fs.readdir(dirPath, { withFileTypes: true });
        } catch {
          return;
        }
        for (const entry of entries) {
          const fullPath = path.join(dirPath, entry.name);
          if (entry.isDirectory()) {
            await walk(fullPath, relPrefix + entry.name + '/');
          } else if (entry.name.endsWith('.md')) {
            result.push({
              path: relPrefix + entry.name,
              name: entry.name.replace('.md', ''),
              type
            });
          }
        }
      }
      await walk(dir, type + '/');
      return result;
    }

    // Read pages directory recursively
    const pageEntries = await readMdFiles(PAGES_DIR, 'pages');
    pages.push(...pageEntries);

    // Read blog directory recursively
    const blogEntries = await readMdFiles(BLOG_DIR, 'blog');
    pages.push(...blogEntries);

    res.json({ pages });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Helper: resolve file path, try with .md extension if not exists
async function resolveContentPath(queryPath) {
  let filePath = path.join(CONTENT_DIR, queryPath);
  // Security check
  const resolvedPath = path.resolve(filePath);
  if (!resolvedPath.startsWith(path.resolve(CONTENT_DIR))) {
    return null;
  }
  // Try exact path first, then with .md extension
  try {
    await fs.access(filePath);
  } catch {
    const withMd = filePath + '.md';
    try {
      await fs.access(withMd);
      filePath = withMd;
    } catch {
      return null;
    }
  }
  return filePath;
}

// Get page content
app.get('/api/page', authMiddleware, async (req, res) => {
  try {
    const filePath = await resolveContentPath(req.query.path);
    if (!filePath) {
      return res.status(404).json({ error: 'File not found' });
    }
    const content = await fs.readFile(filePath, 'utf-8');
    res.json({ content });
  } catch (err) {
    res.status(404).json({ error: 'File not found' });
  }
});

// Save page content
app.put('/api/page', authMiddleware, async (req, res) => {
  try {
    const filePath = await resolveContentPath(req.query.path);
    if (!filePath) {
      return res.status(404).json({ error: 'File not found' });
    }
    await fs.writeFile(filePath, req.body.content, 'utf-8');
    res.json({ success: true });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Upload image
app.post('/api/upload', authMiddleware, upload.single('image'), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: 'No file uploaded' });
    }
    res.json({ url: `/images/${req.file.filename}` });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Publish
app.post('/api/publish', authMiddleware, async (req, res) => {
  try {
    // Run build script
    const { stdout, stderr } = await execPromise(`python3 ${BUILD_SCRIPT}`);
    console.log('Build output:', stdout);
    if (stderr) console.error('Build errors:', stderr);

    // Deploy via scp
    const deployCmd = `scp -r -o StrictHostKeyChecking=no /opt/data/robotdog/output/* ${DEPLOY_HOST}:${DEPLOY_PATH}`;
    const deployResult = await execPromise(deployCmd);
    console.log('Deploy output:', deployResult.stdout);

    res.json({ success: true, message: 'Site published successfully' });
  } catch (err) {
    console.error('Publish error:', err);
    res.status(500).json({ error: err.message });
  }
});

// Error handling middleware
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({ error: err.message });
});

// Start decap-server as subprocess (handles file CRUD)
let decapProcess = null;
function startDecapServer() {
  decapProcess = spawn('node', [path.join(__dirname, 'node_modules', 'decap-server', 'dist', 'index.js')], {
    env: { ...process.env, PORT: String(DECAP_PORT), MODE: 'fs' },
    cwd: '/opt/data/robotdog',
    stdio: ['ignore', 'pipe', 'pipe']
  });
  decapProcess.stdout.on('data', (data) => {
    console.log(`[decap-server] ${data}`);
  });
  decapProcess.stderr.on('data', (data) => {
    console.error(`[decap-server] ${data}`);
  });
  decapProcess.on('exit', (code) => {
    console.log(`[decap-server] exited with code ${code}, restarting in 2s...`);
    setTimeout(startDecapServer, 2000);
  });
}

startDecapServer();

app.listen(PORT, '0.0.0.0', () => {
  console.log(`Admin server running on port ${PORT}`);
  console.log(`Decap CMS proxy → localhost:${DECAP_PORT}`);
  console.log(`Dashboard: http://localhost:${PORT}/`);
  console.log(`Admin UI:  http://localhost:${PORT}/admin/`);
});
