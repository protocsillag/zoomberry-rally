#!/bin/bash
# tools/planpic.sh <track> : top view of a track as shots/plan.jpg
node tools/plan.mjs $1 shots/plan.svg && node -e "import('playwright-core').then(async({chromium})=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const p=await b.newPage({viewport:{width:1100,height:900}});await p.goto('file://'+process.cwd()+'/shots/plan.svg');await p.screenshot({path:'shots/plan.jpg',type:'jpeg'});await b.close()})"
