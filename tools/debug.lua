-- Per-vblank control for the isolated project Flycast. No guest code patches.
local frame, hold, buttons = 0, 0, 0
local function log(name,line)
    local f=io.open(name,'a')
    if f then f:write(frame,' ',line,'\n');f:close() end
end
local function dump(file, addr, len)
    local out = assert(io.open(file,'wb'))
    local m = flycast.memory
    for i = 0,len-1,4096 do
        local t={}
        for j=0,math.min(4096,len-i)-1,4 do
            local v=m.read32(addr+i+j)
            t[#t+1]=string.char(v%256,math.floor(v/256)%256,math.floor(v/65536)%256,math.floor(v/16777216)%256)
        end
        out:write(table.concat(t))
    end
    out:close()
end
local function replace_tile(offset)
    if offset<0 or offset%8~=0 or offset>8388608-131072 then return 'bad offset' end
    local function words(path)
        local f=assert(io.open(path,'rb'))
        local b=f:read('*a');f:close()
        assert(#b==131072)
        local t={}
        for i=1,#b,4 do
            local a,x,y,z=string.byte(b,i,i+3)
            t[#t+1]=a+x*256+y*65536+z*16777216
        end
        return t
    end
    local function addr(i)
        return 0xa5000000+offset/2+math.floor((i-1)/2)*4+(i-1)%2*4194304
    end
    local m=flycast.memory
    local old,new=words('compare.tile'),words('replacement.tile')
    for i=1,#old do
        if m.read32(addr(i))%4294967296~=old[i] then return 'stale texture, skipped' end
    end
    for i=1,#old do m.write32(addr(i),new[i]) end
    return 'applied'
end
local exiting=false
local watch=nil
local function request()
    local f=io.open('command','r')
    if not f then return end
    local line=f:read('*l')
    f:close()
    os.remove('command')
    local cmd,id,arg,len=line:match('^(%w+) (%w+) (%d+) (%d+)$')
    if not cmd then return end
    local m=flycast.memory
    if cmd=='quit' then exiting=true;return
    elseif cmd=='input' then hold=tonumber(len);buttons=tonumber(arg)
    elseif cmd=='tile' then
        local result=replace_tile(tonumber(arg))
        local f=assert(io.open(id..'.result','w'));f:write(result);f:close()
    elseif cmd=='axis' then
        -- Flycast takes a signed 16-bit axis. The Dreamcast reads its high byte.
        flycast.input.setAxis(1,tonumber(arg),(tonumber(len)-128)*256)
    elseif cmd=='watch' then
        local addr=tonumber(arg)
        assert(addr%4==0 and addr>=0x8c000000 and addr<=0x8cfffffc)
        watch={addr=addr,stop=frame+tonumber(len),name=id..'.trace'}
    elseif cmd=='snapshot' then
        dump(id..'.ram',0x8c000000,16777216)
        dump(id..'.vram',0xa5000000,8388608)
    elseif cmd=='dump' then dump(id..'.bin',tonumber(arg),tonumber(len))
    elseif cmd=='video' then
        local meta=assert(io.open(id..'.txt','w'))
        meta:write(string.format('%d %d %d %d %d',m.read32(0xa05f8044),m.read32(0xa05f805c),
                                 m.read32(0xa05f80d0),m.read32(0xa05f80d8),m.read32(0xa05f80dc)))
        meta:close()
    elseif cmd=='shot' then
        local base=m.read32(0xa05f8050)
        local ctrl=m.read32(0xa05f8044)
        local size=m.read32(0xa05f805c)
        local meta=assert(io.open(id..'.txt','w'))
        meta:write(string.format('%d %d %d %d',frame,base,ctrl,size))
        meta:close()
        dump(id..'.bin',0xa5000000+base%8388608,640*480*2)
    end
    local ok=assert(io.open(id..'.done','w'));ok:write(frame);ok:close()
end
flycast_callbacks={overlay=function()
    if exiting then exiting=false;flycast.emulator.exit() end
end,vblank=function()
    frame=frame+1
    local success,err=pcall(request)
    if not success then log('error.log',tostring(err)) end
    if watch then
        local val=flycast.memory.read32(watch.addr)
        if val~=watch.val then
            log(watch.name,string.format('%08x %08x',watch.addr,val))
            watch.val=val
        end
        if frame>=watch.stop then watch=nil end
    end
    if hold>0 then flycast.input.pressButtons(1,buttons);hold=hold-1
    elseif buttons~=0 then flycast.input.releaseButtons(1,buttons);buttons=0 end
    if frame%60==0 then local f=io.open('frame','w');f:write(frame);f:close() end
end}
