const MODELS = new Map([
  ["lite", ["Lite", "换图、短视频、时钟与随姿态变化的动效。上传后可以离线展示。"]],
  ["pro", ["Pro", "触控、会动的角色与 AI 对话。耳机可以在吧唧上直接配对。"]],
  ["ultra", ["Ultra", "按单定制的外壳与角色。耳机可以在吧唧上直接配对。"]],
]);

const parameters = new URL(location.href).searchParams;
const model = MODELS.get(parameters.get("model")?.toLowerCase());
if (model) {
  const label = document.querySelector("#model");
  label.textContent = model[0];
  label.hidden = false;
  document.querySelector("#model-description").textContent = model[1];
}

const identifier = parameters.get("device");
if (identifier && /^[A-Z0-9-]{4,36}$/i.test(identifier)) {
  const label = document.querySelector("#device");
  label.textContent = `设备编号 ${identifier.toUpperCase()}`;
  label.hidden = false;
}

const canvas = document.querySelector("#preview");
const context = canvas.getContext("2d", { alpha: false });
const fileInput = document.querySelector("#photo-file");
const save = document.querySelector("#save-photo");
const status = document.querySelector("#photo-status");
let selection = 0;

function drawGuide() {
  const gradient = context.createLinearGradient(0, 360, 360, 0);
  gradient.addColorStop(0, "#312644");
  gradient.addColorStop(1, "#68747f");
  context.fillStyle = gradient;
  context.fillRect(0, 0, 360, 360);
  context.strokeStyle = "#c4c6d1";
  context.lineWidth = 1;
  context.beginPath();
  context.arc(180, 180, 137, 0, Math.PI * 2);
  context.stroke();
  context.font = '22px -apple-system, "PingFang SC", sans-serif';
  context.textAlign = "center";
  context.textBaseline = "middle";
  context.fillStyle = "#ffffff";
  context.fillText("圆屏预览", 180, 180);
}

async function decodeImage(file) {
  const url = URL.createObjectURL(file);
  try {
    const image = new Image();
    image.src = url;
    await image.decode();
    return image;
  } finally {
    URL.revokeObjectURL(url);
  }
}

fileInput.addEventListener("change", async () => {
  const request = ++selection;
  save.disabled = true;
  drawGuide();
  const file = fileInput.files[0];
  if (!file) {
    status.textContent = "";
    return;
  }
  if (file.size > 24 * 1024 * 1024) {
    status.textContent = "请选择小于 24 MB 的图片。";
    return;
  }
  status.textContent = "正在读取图片…";
  try {
    const image = await decodeImage(file);
    if (request !== selection) return;
    const side = Math.min(image.naturalWidth, image.naturalHeight);
    if (!side) throw new Error("empty image");
    context.fillStyle = "#161519";
    context.fillRect(0, 0, 360, 360);
    context.drawImage(image, (image.naturalWidth - side) / 2,
                      (image.naturalHeight - side) / 2, side, side, 0, 0, 360, 360);
    save.disabled = false;
    status.textContent = "图片已裁好，可保存 360 × 360 JPEG。";
  } catch {
    if (request === selection) status.textContent = "这张图片无法读取。请换一张 JPEG 或 PNG。";
  }
});

save.addEventListener("click", () => {
  const request = selection;
  canvas.toBlob(blob => {
    if (request !== selection) return;
    if (!blob) {
      status.textContent = "图片未能导出，请重新选取。";
      return;
    }
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "badge-360.jpg";
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  }, "image/jpeg", 0.88);
});

drawGuide();
