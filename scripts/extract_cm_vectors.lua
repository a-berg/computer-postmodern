local base=os.getenv('CPM_WORK')..'/'
local source=os.getenv('CPM_SOURCE')..'/'
local font=os.getenv('CPM_FONT')
local design=assert(tonumber(os.getenv('CPM_DESIGN')))
local ppem=assert(tonumber(os.getenv('CPM_PPEM')))
local function json(value)
 local t=type(value)
 if t=='number' then return string.format('%.12g',value) end
 if t=='boolean' then return tostring(value) end
 if t=='string' then return '"'..value:gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n','\\n'):gsub('\r','\\r')..'"' end
 if t=='nil' then return 'null' end
 if t~='table' then error('unsupported '..t) end
 local result={}
 if #value>0 then for _,v in ipairs(value) do result[#result+1]=json(v) end;return '['..table.concat(result,',')..']' end
 local keys={}; for k in pairs(value) do keys[#keys+1]=k end;table.sort(keys)
 for _,k in ipairs(keys) do result[#result+1]=json(k)..':'..json(value[k]) end
 return '{'..table.concat(result,',')..'}'
end
kpse.set_program_name('luatex')
local mp=mplib.new{find_file=function(name,mode,ftype)
 if mode=='w' then return base..font..'-'..name end
 for _,p in ipairs({os.getenv('CPM_MPINPUTS')..'/'..name,source..name,source..name..'.mf'}) do local f=io.open(p);if f then f:close();return p end end
 return kpse.find_file(name,ftype)
end, math_mode='scaled',interaction='nonstop'}
local r=mp:execute('input mfplain; bpppix_:='..string.format('%.12g',.99626*design/ppem)..'; pt:='..string.format('%.12g',ppem/design)..'; hppp:=pt; vppp:=pt; mode_def cpmvector=proofing:=0; fontmaking:=1; tracingtitles:=0; blacker:=0; fillin:=0; o_correction:=1; enddef; mode:=cpmvector; input '..font..';')
local log=io.open(base..font..'-mplib.log','w');log:write(r.log or '');log:close()
if r.status~=0 then error(r.log) end
local glyphs={}
for _,fig in ipairs(r.fig or {}) do
 local c=fig:charcode()
 if c==72 or c==110 or c==111 or c==101 or c==97 then
  local objects={}
  for _,o in ipairs(fig:objects()) do
   local object={}
   for _,k in ipairs({'type','path','htap','pen','color','linejoin','miterlimit','linecap'}) do object[k]=o[k] end
   if o.pen then object.pen_info=mplib.pen_info(o) end
   objects[#objects+1]=object
  end
  glyphs[#glyphs+1]={character=string.char(c),bbox=fig:boundingbox(),objects=objects}
  local eps=io.open(base..font..'-'..c..'.eps','w');eps:write(fig:postscript());eps:close()
 end
end
local out=io.open(base..font..'-vectors.json','w');out:write(json({font=font,mplib_version=mplib.version(),glyphs=glyphs}));out:close()
print(font,#glyphs)
mp:finish()
