import test from 'node:test';
import assert from 'node:assert/strict';
import {applyProbe,summarize} from '../apps/backend/factory/control_ui/operation-state.mjs';
const ok=value=>({status:'fulfilled',value});
const fail=(status,message='error')=>({status:'rejected',reason:{status,message}});
test('handoff 404 then RUNNING keeps operation and avoids false failure',()=>{
 const x={id:'1',state:'QUEUED',progress:0,logs:['accepted']};
 applyProbe(x,fail(404));assert.equal(x.unavailable,undefined);assert.deepEqual(x.logs,['accepted']);
 applyProbe(x,ok({state:'RUNNING',progress:35,logs:['pull']}));assert.equal(x.missingCount,0);assert.equal(x.unavailable,false);assert.equal(summarize([x]).percent,35);
});
test('persistent 404 pauses operation without marking success or submitting again',()=>{
 const x={state:'RUNNING',progress:35,logs:['pull']};
 applyProbe(x,fail(404));applyProbe(x,fail(404));assert.equal(x.unavailable,true);
 assert.deepEqual(summarize([x]),{finished:0,unresolved:0,percent:35,allSucceeded:false});
 applyProbe(x,ok({state:'SUCCEEDED',progress:100}));assert.equal(summarize([x]).allSucceeded,true);
});
test('network error preserves prior status, logs and progress',()=>{
 const x={state:'RUNNING',progress:60,logs:['verify']};
 applyProbe(x,fail(0,'network'));assert.equal(x.state,'RUNNING');assert.equal(x.progress,60);assert.deepEqual(x.logs,['verify']);assert.equal(summarize([x]).unresolved,1);
});
test('failed operation keeps actual progress and terminal count',()=>{
 const entries=[{state:'SUCCEEDED',progress:100},{state:'FAILED',progress:15}];
 assert.deepEqual(summarize(entries),{finished:2,unresolved:0,percent:58,allSucceeded:false});
});
