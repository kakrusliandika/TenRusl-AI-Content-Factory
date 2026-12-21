// Pure operation status transitions, shared by the UI and regression tests.
export const terminal=new Set(['SUCCEEDED','FAILED','INTERRUPTED']);
export function summarize(entries){
  return {finished:entries.filter(x=>terminal.has(x.state)).length,
          unresolved:entries.filter(x=>!terminal.has(x.state)&&!x.unavailable).length,
          percent:entries.length?Math.round(entries.reduce((n,x)=>n+Math.max(0,Math.min(100,Number(x.progress)||0)),0)/entries.length):0,
          allSucceeded:entries.length>0&&entries.every(x=>x.state==='SUCCEEDED')};
}
export function applyProbe(entry,result){
  if(result.status==='fulfilled'){
    Object.assign(entry,result.value,{missingCount:0,pollNote:'',unavailable:false});
    return false;
  }
  const error=result.reason;
  if(error.status===404){
    entry.missingCount=(entry.missingCount||0)+1;
    entry.pollNote='Status tidak ditemukan pada agen.';
    if(entry.missingCount>=2){entry.unavailable=true;entry.pollNote='Status tidak ditemukan. Operasi mungkin berasal dari RC.2 atau riwayat telah kedaluwarsa. Periksa status container sebelum mengulang.'}
  }else{
    entry.pollNote='Status terakhir dipertahankan: '+error.message;
  }
  return true;
}
