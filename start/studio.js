'use strict';
const el = id => document.getElementById(id);
const chapters = [
  [0, '海湾七号站', '微缩场景'],
  [5, '接住一颗星', '角色动画'],
  [11.5, '野签', '界面动效'],
  [18, '相位花园', '音乐可视化'],
  [23, '边线以内', '模拟回放']
];
const movie = el('film');
const start = el('play');
let pending = null;
function unavailable() {
  start.hidden = true;
  movie.controls = true;
  el('mediaStatus').textContent = '请完整解压后再打开本页。也可用本机播放器打开 CineJot-Examples-Vol02 中的 30s.mp4。';
}
function watch(at) {
  if (movie.error) return unavailable();
  if (movie.readyState) movie.currentTime = at;
  else pending = at;
  movie.play().catch(err => {
    if (err.name === 'AbortError') return;
    if (err.name === 'NotAllowedError') {
      start.hidden = true;
      movie.controls = true;
      el('mediaStatus').textContent = '请点击视频播放器里的播放键。';
    } else unavailable();
  });
}
function highlight() {
  Array.from(el('scenes').children).forEach((button, i) => {
    const active = movie.currentTime >= chapters[i][0] &&
                   (!chapters[i + 1] || movie.currentTime < chapters[i + 1][0]);
    button.setAttribute('aria-current', String(active));
  });
}
chapters.forEach(([sec, title, type]) => {
  const button = document.createElement('button');
  const time = document.createElement('time');
  const name = document.createElement('b');
  const label = document.createElement('small');
  time.dateTime = 'PT' + sec + 'S';
  time.textContent = '00:' + (sec < 10 ? '0' : '') + sec;
  name.textContent = title;
  label.textContent = type;
  button.append(time, name, label);
  button.onclick = () => {
    watch(sec);
    if (movie.getBoundingClientRect().top < 0) movie.scrollIntoView({block: 'center'});
  };
  el('scenes').append(button);
});
start.hidden = false;
movie.controls = false;
start.onclick = () => watch(0);
movie.onloadedmetadata = () => {
  if (pending !== null) { movie.currentTime = pending; pending = null; }
};
movie.ontimeupdate = movie.onseeked = highlight;
movie.onplay = () => {
  if (frame) { pauseTitle(); resuming = true; }
  start.hidden = true;
  movie.controls = true;
  el('mediaStatus').textContent = '';
};
movie.onended = () => {
  start.hidden = false;
  movie.controls = false;
};
movie.onerror = unavailable;
if (movie.error) unavailable();
highlight();

// Pass exactly the same configuration to preview, export and the full editor.
const canvas = el('canvas');
const scrub = el('scrub');
const styles = {
  type: ['tide', '#ff8964'],
  folio: ['folio', '#c44925'],
  horizon: ['cinema', '#f99772']
};
const previewTime = 2.2;
let scene = 'type', frame = 0;
function settings() {
  const [theme, accent] = styles[scene];
  return {
    aspect: '16:9', id: scene,
    options: {
      text: el('headline').value.trim() || '未命名',
      subtitle: el('byline').value.trim(),
      theme, accent, duration: 3, delay: 0, value: 86, fontScale: 1
    }
  };
}
function paint(t) {
  scrub.value = t;
  el('elapsed').value = Number(scrub.value).toFixed(2) + ' / 3 s';
  const item = settings();
  window.CineJot.draw(canvas, item.id, Number(scrub.value), item.options);
  canvas.setAttribute('aria-label', '片头预览 · ' + item.options.text);
}
function pauseTitle() {
  cancelAnimationFrame(frame);
  frame = 0;
  el('replay').textContent = Number(scrub.value) === 3 ? '重播' : '播放';
}
function preview() {
  pauseTitle();
  el('editStatus').textContent = '';
  paint(previewTime);
  el('replay').textContent = '播放';
}
let resuming = false;
el('replay').onclick = () => {
  if (frame) { pauseTitle(); resuming = true; return; }
  movie.pause();
  const offset = resuming && Number(scrub.value) < 3 ? Number(scrub.value) : 0;
  const startTime = performance.now() - offset * 1000;
  resuming = false;
  el('replay').textContent = '暂停';
  function tick(now) {
    const t = Math.max(0, (now - startTime) / 1000);
    paint(Math.min(t, 3));
    if (t >= 3) pauseTitle();
    else frame = requestAnimationFrame(tick);
  }
  frame = requestAnimationFrame(tick);
};
scrub.oninput = () => { pauseTitle(); resuming = true; paint(Number(scrub.value)); };
for (const button of el('presets').children) {
  button.onclick = () => {
    scene = button.dataset.scene;
    for (const other of el('presets').children) other.setAttribute('aria-pressed', String(button === other));
    resuming = false;
    preview();
  };
}
el('headline').oninput = el('byline').oninput = () => { resuming = false; preview(); };
document.addEventListener('visibilitychange', () => {
  if (document.hidden && frame) { pauseTitle(); resuming = true; }
});
function save(blob, name) {
  if (!blob || !blob.size) {
    el('editStatus').textContent = '没有生成文件，请重新尝试。';
    return;
  }
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
  el('editStatus').textContent = '已请求下载 ' + name;
}
el('json').onclick = () => {
  const data = JSON.stringify(settings(), null, 2);
  save(new Blob([data], {type: 'application/json'}), 'cinejot-' + scene + '.json');
};
el('png').onclick = () => {
  if (frame) { pauseTitle(); resuming = true; }
  const name = 'cinejot-' + scene + '.png';
  canvas.toBlob(blob => save(blob, name), 'image/png');
};
if (window.CineJot) preview();
else {
  el('editStatus').textContent = '缺少动效引擎。请保留 cinejot-astra-studio 目录并重新打开。';
  document.querySelectorAll('#edit input,#edit button').forEach(b => b.disabled = true);
}

const prompts = [
  '给一盏折纸灯设计 6 秒、24 fps 的竖屏短片。用三镜讲清折叠、展开、亮灯，第三镜在第 4 秒开始，开关声与灯光同时出现。只交分镜 CSV 和声音事件 CSV，检查两张表能否对齐，先不渲染。',
  '用附件中的 JSON 做一支 3 秒、16:9、24 fps 的片头。保留片名、主题与强调色，按 1280 × 720 输出无声 MP4，核对帧数，附一帧片名完整出现的预览。若缺少运行环境，请列出具体缺项。',
  '只分析我附上的参考片。先完整看和听，再按时间码拆镜头。为每个镜头写明主体、构图、运动与声音线索，分开描述观察和推测。给出一个用不同题材重做同种转场的方案。',
  '对附件视频中我指出的目标先试跟两秒。用逐帧坐标检查目标身份和遮挡，失去目标时暂停画轨迹。保留原声和画幅，交轨迹表和低分辨率预览，未标定时不估算真实速度。',
  '用所附音乐开头 12 秒做方形可视化。低频控制粒子密度，中频推动波形起伏，高频点亮边缘。先输出频段数据和时间表，再交一版带原声的预演，并核对三处重音的同步。',
  '只审查所附成片，找出疑似闪帧、异常停顿、字幕越界和声画错位。逐条写明时间、证据、影响和修改建议，回看相邻帧排除误报。保留原工程，不改片。'
];
function showPrompt() {
  el('request').textContent = '用 $cinejot-astra-studio ' + prompts[el('task').selectedIndex];
  el('copied').textContent = '';
}
el('task').onchange = showPrompt;
showPrompt();
el('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(el('request').textContent);
    el('copied').textContent = '已复制';
  } catch {
    const selection = window.getSelection();
    selection.selectAllChildren(el('request'));
    let ok = false;
    try { ok = document.execCommand('copy'); } catch {}
    if (ok) selection.removeAllRanges();
    el('copied').textContent = ok ? '已复制' : '已选中文字，请手动复制';
  }
};
