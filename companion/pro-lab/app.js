'use strict';
const $ = (id) => document.getElementById(id);
const canvas = $('character');
const ctx = canvas.getContext('2d');
const video = $('video');
const file = $('file');
const banners = $('media-status');
const messages = [];
let mode = 'character';
let photo = null;
let mediaURL = null;
let anchors = [];
let calibrating = false;
let blinkUntil = 0;
let nodUntil = 0;
let speaking = false;
let pending = false;
let activeSpeech = null;
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const LANDMARKS = ['左眼', '右眼', '嘴'];

function ellipse(x, y, rx, ry, color) {
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();
}

function cover(image) {
  const size = Math.min(image.naturalWidth, image.naturalHeight);
  ctx.drawImage(image, (image.naturalWidth - size) / 2, (image.naturalHeight - size) / 2,
    size, size, 0, 0, 480, 480);
}

function sampleFeature(anchor, width, height, scale) {
  const extent = Math.min(photo.naturalWidth, photo.naturalHeight);
  const sx = (photo.naturalWidth - extent) / 2 + (anchor.x - width / 2) * extent / 480;
  const sy = (photo.naturalHeight - extent) / 2 + (anchor.y - height / 2) * extent / 480;
  if (scale < 1 && sy >= height * extent / 960) {
    ctx.drawImage(photo, sx, sy - height * extent / 960, width * extent / 480,
      height * extent / 960, anchor.x - width / 2, anchor.y - height / 2, width, height);
  }
  ctx.drawImage(photo, sx, sy, width * extent / 480, height * extent / 480,
    anchor.x - width / 2, anchor.y - height * scale / 2, width, height * scale);
}

function paint(now) {
  if (mode !== 'video') {
    ctx.fillStyle = '#101835';
    ctx.fillRect(0, 0, 480, 480);
    const live = mode === 'character' && !calibrating && !motion.matches;
    const blink = live && (now < blinkUntil || now % 4600 > 4440);
    const mouth = live && speaking ? (Math.sin(now / 69) + 1) / 2 : 0;
    ctx.save();
    if (live) {
      const nod = now < nodUntil ? Math.sin((nodUntil - now) * Math.PI / 480) : 0;
      ctx.translate(240, 240 + Math.sin(now / 900) * 3 + nod * 14);
      ctx.rotate(nod * 0.11);
      ctx.translate(-240, -240);
    }
    if (photo) {
      cover(photo);
      if (live && anchors.length === 3) {
        if (blink) for (const eye of anchors.slice(0, 2)) sampleFeature(eye, 52, 22, 0.22);
        if (mouth) sampleFeature(anchors[2], 55, 22, 0.8 + mouth * 0.8);
      }
    } else if (mode === 'character') {
      ellipse(240, 253, 153, 154, '#222c56');
      ellipse(240, 394, 131, 65, '#647bb4');
      ellipse(240, 224, 122, 125, '#b0aaf3');
      ellipse(240, 252, 91, 89, '#f3d4d0');
      ellipse(195, 245, 12, blink ? 2 : 17, '#282841');
      ellipse(285, 245, 12, blink ? 2 : 17, '#282841');
      ellipse(240, 291, 14, 4 + mouth * 10, '#923a5c');
      ellipse(170, 271, 13, 5, '#eaa8b7');
      ellipse(310, 271, 13, 5, '#eaa8b7');
    }
    ctx.restore();
    if (calibrating) {
      for (const point of anchors) ellipse(point.x, point.y, 5, 5, '#e2f2ff');
    }
  }
  requestAnimationFrame(paint);
}
requestAnimationFrame(paint);

async function locateFeatures(image, identity) {
  if (mode !== 'character' || anchors.length || calibrating) return;
  const square = document.createElement('canvas');
  square.width = square.height = 480;
  const source = Math.min(image.naturalWidth, image.naturalHeight);
  square.getContext('2d').drawImage(image, (image.naturalWidth - source) / 2,
    (image.naturalHeight - source) / 2, source, source, 0, 0, 480, 480);
  try {
    const imageData = await new Promise(resolve => square.toBlob(resolve, 'image/jpeg', 0.75));
    if (!imageData || mediaURL !== identity || mode !== 'character') return;
    const response = await fetch('/api/landmarks', {method: 'POST', headers: {'X-Badge-Pro': '1'},
      body: imageData});
    if (!response.ok) return;
    const result = await response.json();
    if (mediaURL !== identity || photo !== image || mode !== 'character' || calibrating || anchors.length) return;
    if (result.anchors.length === 3 && result.anchors.every(({x, y}) => x > 0 && x < 1 && y > 0 && y < 1)) {
      anchors = result.anchors.map(({x, y}) => ({x: x * 480, y: y * 480}));
      banners.textContent = '已定位眼睛和嘴，可点按重新校准。';
    } else {
      banners.textContent = '可在圆屏上手动校准眼睛和嘴。';
    }
  } catch {
    // The local feature detector is optional.
  }
}

function clearMedia() {
  video.pause();
  video.removeAttribute('src');
  video.load();
  if (mediaURL) URL.revokeObjectURL(mediaURL);
  mediaURL = null;
  photo = null;
  anchors = [];
  calibrating = false;
  $('calibrate').hidden = true;
}

function chooseMode(next) {
  if (next === mode) return;
  if (mode === 'video' || next === 'video') {
    clearMedia();
    file.value = '';
  }
  mode = next;
  video.hidden = next !== 'video';
  canvas.hidden = next === 'video';
  file.accept = next === 'video' ? 'video/*' : 'image/*';
  file.parentElement.firstChild.textContent = next === 'video' ? '选取视频' : '选取图片';
  $('moves').hidden = next !== 'character';
  $('calibrate').hidden = !(next === 'character' && photo);
  calibrating = false;
  banners.textContent = next === 'video' ? '选取一条短片预览。' : '';
  if (next === 'character' && photo) locateFeatures(photo, mediaURL);
  document.querySelectorAll('[data-mode]').forEach(button =>
    button.setAttribute('aria-pressed', String(button.dataset.mode === next)));
}
document.querySelectorAll('[data-mode]').forEach(button =>
  button.addEventListener('click', () => chooseMode(button.dataset.mode)));
file.addEventListener('change', () => {
  const picked = file.files[0];
  if (!picked) return;
  clearMedia();
  if (picked.size > 80 * 1024 * 1024) {
    banners.textContent = '请选择 80 MB 以内的素材。';
    return;
  }
  mediaURL = URL.createObjectURL(picked);
  if (mode === 'video') {
    const url = mediaURL;
    video.src = url;
    video.play().then(() => {
      if (mediaURL === url) banners.textContent = '短片静音循环。';
    }).catch(() => {
      if (mediaURL === url) banners.textContent = '无法播放。试试 MP4 短片。';
    });
    return;
  }
  const image = new Image();
  const url = mediaURL;
  image.onload = () => {
    if (mediaURL !== url) return;
    photo = image;
    $('calibrate').hidden = mode !== 'character';
    banners.textContent = '已居中裁切。';
    locateFeatures(image, url);
  };
  image.onerror = () => {
    if (mediaURL === url) banners.textContent = '无法读取图片。试试 JPG 或 PNG。';
  };
  image.src = url;
});
$('calibrate').addEventListener('click', () => {
  if (!photo) return;
  anchors = [];
  calibrating = true;
  banners.textContent = '在圆屏上点按左眼。';
});
canvas.addEventListener('click', (event) => {
  if (!calibrating) return;
  const box = canvas.getBoundingClientRect();
  anchors.push({x: (event.clientX - box.left) * 480 / box.width,
    y: (event.clientY - box.top) * 480 / box.height});
  calibrating = anchors.length < 3;
  banners.textContent = calibrating ? '在圆屏上点按' + LANDMARKS[anchors.length] + '。' : '校准完成。';
});
$('blink').addEventListener('click', () => { blinkUntil = performance.now() + 230; });
$('nod').addEventListener('click', () => { nodUntil = performance.now() + 480; });

function speak(text) {
  if (!('speechSynthesis' in window)) return;
  speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = 'zh-CN';
  activeSpeech = utterance;
  utterance.onstart = () => { if (activeSpeech === utterance) speaking = true; };
  utterance.onend = utterance.onerror = () => { if (activeSpeech === utterance) speaking = false; };
  speechSynthesis.speak(utterance);
}
$('sample').addEventListener('click', () => speak('你好，我是你的吧唧。'));
$('stop').addEventListener('click', () => {
  if ('speechSynthesis' in window) speechSynthesis.cancel();
  activeSpeech = null;
  speaking = false;
});
const Recognizer = window.SpeechRecognition || window.webkitSpeechRecognition;
$('mic').disabled = !Recognizer;
$('mic').addEventListener('click', () => {
  if (!Recognizer) return;
  const recog = new Recognizer();
  recog.lang = 'zh-CN';
  $('mic').disabled = true;
  recog.onresult = (event) => { $('message').value = event.results[0][0].transcript.slice(0, 400); };
  recog.onerror = () => { $('chat-status').textContent = '听写失败，可以直接输入。'; };
  recog.onend = () => { $('mic').disabled = false; };
  try { recog.start(); } catch { $('mic').disabled = false; }
});
function addLine(role, content) {
  const line = document.createElement('p');
  line.textContent = (role === 'user' ? '你　' : '角色　') + content;
  $('messages').appendChild(line);
  $('messages').scrollTop = $('messages').scrollHeight;
}
$('chat').addEventListener('submit', async (event) => {
  event.preventDefault();
  const content = $('message').value.trim();
  if (!content || pending) return;
  pending = true;
  $('send').disabled = true;
  $('chat-status').textContent = '等角色回复…';
  try {
    const input = {role: 'user', content};
    const response = await fetch('/api/chat', {method: 'POST',
      headers: {'X-Badge-Pro': '1', 'Content-Type': 'application/json'},
      body: JSON.stringify({messages: [...messages.slice(-6), input]})});
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    const answer = {role: 'assistant', content: result.reply};
    messages.push(input, answer);
    addLine(input.role, input.content);
    addLine(answer.role, answer.content);
    if ($('message').value.trim() === content) $('message').value = '';
    $('chat-status').textContent = '';
    speak(answer.content);
  } catch (error) {
    $('chat-status').textContent = error.message || '对话失败，请重试。';
  } finally {
    pending = false;
    $('send').disabled = false;
  }
});
