// Exercise the browser script on asymmetric real plans without a display server.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const file = fs.readFileSync(process.argv[2], 'utf8');
let script = file;
if (file.trimStart().startsWith('{')) {
    const rows = JSON.parse(file).shots;
    const legend = Object.fromEntries(rows.flatMap(s => s.blocks.map(b => [b[3], [b[3], b[3]]])));
    script = fs.readFileSync(__dirname+'/guide.html', 'utf8').replace('%%DATA%%', JSON.stringify({rows, legend}));
}
const elements = {}, labels = [], outlines = [];
const ctx = {
    clearRect(){labels.length = outlines.length = 0;},
    fillRect(){}, fillText(...args){labels.push(args);},
    strokeRect(...args){outlines.push([...args, this.strokeStyle]);}
};
class Element {
    constructor(){this.style={};this.width=1400;this.value=-1;this.children=[];}
    add(o){this.children.push(o);}
    append(...o){this.children.push(...o);}
    replaceChildren(){this.children=[];}
    getContext(){return ctx;}
    getBoundingClientRect(){return {left:17,top:39,width:this.width/3,height:this.height/3};}
    stepDown(){this.value--;}
    stepUp(){this.value++;}
    click(){}
}
let download;
const document = {
    getElementById(id){return elements[id] ??= new Element();},
    createTextNode(t){return t;}, createElement(){return new Element();}
};
const context = vm.createContext({document,Option:Element,Blob,setTimeout(){},
    URL:{createObjectURL(b){download=b;return 'blob:test';}}});
const run = source => vm.runInContext(source, context);
run(script.split('<script>')[1].split('</script>')[0]);
const {grid,slider,next,prev,lesson,below,read,csv} = elements;
const {blocks,rows,cell,ox,oz,xmin,zmax,dz,legend} = run('({blocks,rows,cell,ox,oz,xmin,zmax,dz,legend})');
assert.equal(lesson.children.length,rows.length);
assert.equal(slider.value,0);
for (const [label,x,y] of labels.filter(t=>t[1]<ox)) {
    const i = Math.floor((y-oz-8)/cell);
    assert.equal(label,zmax-i);
}
for (const [x,y,w,h,stroke] of outlines) {
    const atX=xmin+Math.round((x-ox)/cell),atZ=zmax-Math.round((y-oz)/cell);
    assert.equal(stroke==='#636f90',atX===0 || atZ===0);
}
assert(dz>0 && labels.some(t=>t[1]<ox));
next.onclick();assert.equal(slider.value,1);prev.onclick();assert.equal(slider.value,0);
below.checked=true;below.onchange();
for (const [step,row] of rows.entries()) {
    lesson.value=step;lesson.onchange();
    assert.equal(run('selection.length'),row.blocks.length);
    assert.equal(slider.value,Math.min(...row.blocks.map(b=>b[1])));
    const [x,y,z,m] = row.blocks.find(b=>b[1]===slider.value);
    grid.onclick({clientX:17+(ox+(x-xmin+.5)*cell)/3,clientY:39+(oz+(zmax-z+.5)*cell)/3});
    assert(read.textContent.includes('X '+x+'   Y '+y+'   Z '+z+'   ·   '+legend[m][1]+'   ·   '+legend[m][0]));
}
csv.onclick();
download.text().then(s=>{
    assert.equal(s.split('\n').length,blocks.length+1);
    console.log(rows.length+' lessons, axes, scaled taps and '+blocks.length+' CSV placements verified');
});
