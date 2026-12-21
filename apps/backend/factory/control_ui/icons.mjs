// Original compact line icon set. No remote assets, no innerHTML.
const paths={
 home:'M3 10 12 3l9 7v10h-6v-6H9v6H3z',
 apps:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
 history:'M3 12a9 9 0 1 0 3-6.7L3 8m0-5v5h5m4-1v5l4 2',
 backup:'M4 5h16v4H4zm1 4v11h14V9m-10 4 3 3 3-3m-3-2v5',
 shield:'M12 3 21 7v5c0 5-4 8-9 10-5-2-9-5-9-10V7zM8 12l3 3 5-6',
 book:'M3 5c4-2 7-1 9 1 2-2 5-3 9-1v15c-4-2-7-1-9 1-2-2-5-3-9-1zM12 6v15',
 network:'M4 4h5v5H4zM15 4h5v5h-5zM10 15h5v5h-5zM6.5 9v3h11V9M12 12v3',
 cpu:'M7 7h10v10H7zM3 9h4m-4 6h4m10-6h4m-4 6h4M9 3v4m6-4v4m-6 10v4m6-4v4',
 disk:'M4 5h16l2 11H2zM2 16v4h20v-4M6 18h1m3 0h1',
 database:'M4 6c0-5 16-5 16 0v12c0 5-16 5-16 0zM4 6c0 5 16 5 16 0M4 12c0 5 16 5 16 0',
 robot:'M6 7h12v12H6zM12 3v4M9 12h.1m5.9 0h.1M9 16h6M3 10v6m18-6v6',
 code:'M8 6 2 12l6 6m8-12 6 6-6 6m-2-15-4 18',
 terminal:'M3 4h18v16H3zM7 9l3 3-3 3m6 0h4',
 audio:'M3 10v4m4-7v10m5-14v18m5-14v10m4-7v4',
 image:'M3 4h18v16H3zM3 16l5-5 4 4 3-3 6 6M15 8h.1',
 search:'M10 4a6 6 0 1 0 0 12 6 6 0 0 0 0-12m5 11 5 5',
 cloud:'M6 18a5 5 0 0 1-1-10 7 7 0 0 1 13 1 4.5 4.5 0 0 1 0 9z',
 video:'M3 5h18v14H3zM10 9l5 3-5 3z',
 chart:'M3 3v18h18M7 16v-4m5 4V8m5 8V5',
 gear:'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8M10 2h4l1 4 4 1 3 4-3 2-1 5-4 1-2 3-3-3-4-1-1-4-2-3 3-3 4-1z',
 check:'M4 12l5 5L20 6',
 refresh:'M20 7v5h-5M4 17v-5h5M5 8a8 8 0 0 1 14-1m0 9a8 8 0 0 1-14 1',
 plus:'M12 4v16M4 12h16',
 };
export function icon(name){
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
 svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('width','22');svg.setAttribute('height','22');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','1.8');svg.setAttribute('stroke-linecap','round');svg.setAttribute('stroke-linejoin','round');svg.setAttribute('aria-hidden','true');
 const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',paths[name]||paths.apps);svg.append(path);return svg
}
export function componentIcon(id){
 if(['n8n','9router','freellmapi','mcp'].includes(id))return 'network';
 if(['llama','ollama','pydantic_ai','model-llama'].includes(id))return 'robot';
 if(['piper','whisper','silero','voicebox','model-piper','model-whisper'].includes(id))return 'audio';
 if(['opencv','comfyui','stock'].includes(id))return 'image';
 if(['searxng','rss','trafilatura'].includes(id))return 'search';
 if(['pysubs2','libass','skills'].includes(id))return 'book';
 if(['cli','git','docker','tools-pack'].includes(id))return 'terminal';
 if(['rclone','drive','r2','workers'].includes(id))return 'cloud';
 if(['redis'].includes(id))return 'database';
 if(['analytics'].includes(id))return 'chart';
 if(['policy'].includes(id))return 'shield';
 return 'video';
}
