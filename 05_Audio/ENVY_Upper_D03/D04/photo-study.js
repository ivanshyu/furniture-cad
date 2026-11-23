// Viewer-only study. Positions and sizes below are illustrative; never export to CAM.
function createPhotoStudy(THREE, parent) {
  const deck = new THREE.Group(), channel = new THREE.Group();
  parent.add(deck, channel);
  const black = 0x36393b, opening = 0x101719, white = 0xd5d5c9;
  function place(group, geometry, color, x, y, z) {
    const m = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({color, roughness:.76}));
    m.position.set(x,y,z); group.add(m); return m;
  }
  function box(g,c,x,y,z,w,d,h){return place(g,new THREE.BoxGeometry(w,d,h),c,x,y,z);}
  function disk(g,c,x,y,z,r,h) {
    const m=place(g,new THREE.CylinderGeometry(r,r,h,32),c,x,y,z);
    m.rotation.x=Math.PI/2;return m;
  }
  // Photo 1: dark surface marks designate opening zones; they are not cut-throughs.
  for(const [x,y] of [[83,67],[247,67],[51,134],[279,134]]){
    for(const a of [0.4,2.45,4.55]){
      box(deck,opening,x+27*Math.cos(a),y+27*Math.sin(a),88.2,12,2,.4).rotation.z=a+Math.PI/2;
    }
  }
  box(deck,opening,165,29,88.2,39,10,.4);
  for(let group=0;group<3;group++)for(let i=0;i<3;i++)
    box(deck,opening,316.25,220+group*27,151+i*3,.5,18,1.2);
  for(const x of [24,306])disk(deck,white,x,199,89,6,2.5);
  // Photo 2: retain the original slotted floor; add the visible raised boundaries.
  for(const x of [150,180])box(channel,black,x,97,96.6,2.2,194,7.8);
  box(channel,black,165,17,98,27.5,8,5.5);
  // Power mark only: the image does not establish whether the bar moves.
  const arc=place(channel,new THREE.TorusGeometry(1.75,.18,6,30,Math.PI*1.63),white,165,17,100.85);
  arc.rotation.z=Math.PI*.685;
  box(channel,white,165,18.65,100.86,.36,1.9,.22);
  // Front surround with dial clearance. Shape is a study, not a traced part outline.
  const face=new THREE.Shape();
  face.moveTo(-38,0);face.lineTo(-38,46);face.lineTo(-32,47);face.lineTo(-20,42);
  face.lineTo(20,42);face.lineTo(32,47);face.lineTo(38,46);face.lineTo(38,0);
  face.lineTo(33,0);face.absarc(0,0,33,0,Math.PI,false);face.closePath();
  const m=place(channel,new THREE.ExtrudeGeometry(face,{depth:2,bevelEnabled:false,curveSegments:28}),black,165,-5.2,50);
  m.rotation.x=Math.PI/2;
  for(const x of [133,197]){
    place(channel,new THREE.CylinderGeometry(1.7,1.7,.65,20),0x737679,x,-7.4,89);
  }
  function show(mode){deck.visible=mode==='photoDeck';channel.visible=mode==='photoChannel';}
  show('');return {show};
}
