import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder} from 'meshoptimizer';import {dequantize} from '@gltf-transform/functions';import fs from 'fs';
await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const T='/tmp/claude-tool-results/5d01460f-508a-51b8-ad22-10aea1b8aad7/';const f=fs.readdirSync(T).find(x=>x.endsWith('02c4d4f4.js'));
const s=fs.readFileSync(T+f,'utf8'),i=s.search(/["'`]/);const b64=s.slice(i+1,s.lastIndexOf(s[i]));
const A=await io.readBinary(new Uint8Array(Buffer.from(b64,'base64')));const B=await io.read('/home/claude/work/old.glb');
for(const a of B.getRoot().listAnimations())a.dispose();
const N={};for(const n of B.getRoot().listNodes())N[n.getName()]=n;const buf=B.getRoot().listBuffers()[0];
// compare rest poses
let md=0;for(const n of A.getRoot().listNodes()){const m=N[n.getName()];if(m&&/Head|Hand|Hip|Thigh/.test(n.getName())){const p=n.getTranslation(),q=m.getTranslation();md=Math.max(md,Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2]))}}console.log('rest diff',md);
for(const a of A.getRoot().listAnimations()){const nm=a.getName();if(/^Pose/.test(nm))continue;const an=B.createAnimation(nm);let mx=0,miss=0;
 for(const c of a.listChannels()){const n=N[c.getTargetNode()?.getName()];if(!n){miss++;continue}const sm=c.getSampler();const I=sm.getInput(),O=sm.getOutput();const el=O.getElementSize();
  const ia=new Float32Array(I.getCount());for(let k=0;k<ia.length;k++)ia[k]=I.getScalar(k);const oa=new Float32Array(O.getCount()*el),t=[];for(let k=0;k<O.getCount();k++){O.getElement(k,t);oa.set(t,k*el)}mx=Math.max(mx,ia.at(-1));
  const ni=B.createAccessor().setType('SCALAR').setArray(ia).setBuffer(buf),no=B.createAccessor().setType(O.getType()).setArray(oa).setBuffer(buf);
  const ns=B.createAnimationSampler().setInput(ni).setOutput(no).setInterpolation(sm.getInterpolation());an.addSampler(ns).addChannel(B.createAnimationChannel().setTargetNode(n).setTargetPath(c.getTargetPath()).setSampler(ns))}
 console.log(nm,mx.toFixed(2),an.listChannels().length,'missing',miss)}
const {prune}=await import('@gltf-transform/functions');await B.transform(prune({keepLeaves:true}));await io.write('/home/claude/tent/src/clown.glb',B);
