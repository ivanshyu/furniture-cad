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
  // R1 already contains the openings and bridge; only uncertain surface details overlay CAD.
  for(const x of [24,306])disk(deck,white,x,199,89,6,2.5);
  const arc=place(channel,new THREE.TorusGeometry(1.75,.18,6,30,Math.PI*1.63),white,165,29.5,99.6);
  arc.rotation.z=Math.PI*.685;
  box(channel,white,165,31.15,99.62,.36,1.9,.22);
  function show(mode){deck.visible=mode==='photoDeck';channel.visible=mode==='photoChannel';}
  show('');return {show};
}
