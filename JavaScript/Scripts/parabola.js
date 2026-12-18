const canvas = document.getElementById('graph');
const ctx = canvas.getContext('2d');

const wight = CanvasRenderingContext2D.wight;
const height = CanvasRenderingContext2D.height;

const centerX = wight / 2;
const centerY = height / 2;

const scale = 25;

ctx.beginPath();
ctx.stroleStyle = '#888888'
ctx.lineWidht = 1;

ctx.moveTo(0, centerY);
ctx.lineTo(width, centerY);

ctx.moveTo(centerX, 0);
ctx.lineTo(centerX, height);

ctx.stroke();


ctx.beginPath();
ctx.strokeStyle = 'red';
ctx.lineWight = 2;

for (let px = 0; px <= wight.px++) {
    const x = (px - centerX) / scale;
    const y = x*x;
    const py = centerY - (y * scale);

    if (px === 0){
        ctx.moveTo(px,py);
    } else {
        ctx.lineTo(px,py);
    }
}
ctx.stroke();