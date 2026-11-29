import ctypes as C
import os

os.environ["LIBGL_ALWAYS_SOFTWARE"] = "true"
os.environ["MESA_SHADER_CACHE_DISABLE"] = "true"
egl, gl = C.CDLL("libEGL.so.1"), C.CDLL("libGL.so.1")
p, i, u = C.c_void_p, C.c_int, C.c_uint

def bind(lib, name, ret, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = ret, args
    return fn

def e(name, ret, *args):
    return bind(egl, "egl" + name, ret, *args)

def g(name, ret, *args):
    return bind(gl, "gl" + name, ret, *args)

display = e("GetPlatformDisplay",p,u,p,p)(0x31DD,None,None)
assert display and e("Initialize",u,p,p,p)(display,None,None)
assert e("BindAPI",u,u)(0x30A2)
cfg, n = p(), i()
attrs = (i*15)(0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3032,0,0x3038)
assert e("ChooseConfig",u,p,p,p,i,p)(display,attrs,C.byref(cfg),1,C.byref(n)) and n.value == 1
W,H = 5,2
surface = e("CreatePbufferSurface",p,p,p,p)(display,cfg,(i*5)(0x3057,W,0x3056,H,0x3038))
context = e("CreateContext",p,p,p,p,p)(display,cfg,None,(i*7)(0x3098,4,0x30FB,5,0x30FD,1,0x3038))
assert surface and context and e("MakeCurrent",u,p,p,p,p)(display,surface,surface,context)
getstr = g("GetString",C.c_char_p,u)
print(getstr(0x1F01).decode())
print(getstr(0x1F02).decode())

g("Viewport",None,i,i,i,i)(0,0,W,H)
for flag in (0x0BD0, 0x809D, 0x0BE2, 0x0B71, 0x8DB9):
    g("Disable",None,u)(flag) # dither, MSAA, blend, depth, framebuffer sRGB
vao=u()
g("GenVertexArrays",None,i,p)(1,C.byref(vao))
g("BindVertexArray",None,u)(vao)

def shader(stage,source):
    ident=g("CreateShader",u,u)(stage)
    src=(C.c_char_p*1)(source.encode())
    g("ShaderSource",None,u,i,p,p)(ident,1,src,None)
    g("CompileShader",None,u)(ident)
    ok=i()
    g("GetShaderiv",None,u,u,p)(ident,0x8B81,C.byref(ok))
    if not ok.value:
        buf=C.create_string_buffer(8192)
        g("GetShaderInfoLog",None,u,i,p,p)(ident,len(buf),None,buf)
        raise RuntimeError(buf.value.decode())
    return ident

vertex = shader(0x8B31, """#version 450 core
void main() {
    const vec2 p[3] = vec2[3](vec2(-1,-1),vec2(3,-1),vec2(-1,3));
    gl_Position = vec4(p[gl_VertexID],0,1);
}
""")
fragment = shader(0x8B30, """#version 450 core
out vec4 color;
void main() {
    int k = int(gl_FragCoord.x);
    // Column 0 reference; 1/2 original point at yaw 30/40;
    // 3 same pose as 0 but near=1; 4 actually move to 12 m at yaw 0.
    float n = k == 3 ? 1.0 : 0.1;
    float f = 100.0;
    float range = k == 4 ? 12.0 : 20.0;
    float theta = radians(k == 1 ? 30.0 : k == 2 ? 40.0 : 0.0);
    float z = range * cos(theta);
    float ndc_x = -tan(theta) / tan(radians(50.0));
    // Synthetic raw depth for finite perspective, reverse Z in [0,1].
    float raw = n * (f-z) / ((f-n)*z);
    float linear_z = n*f / (n + raw*(f-n));
    float x = ndc_x * linear_z * tan(radians(50.0));
    float radial = length(vec2(x, linear_z));
    float near_axial = max(linear_z-n,0.0);
    if (gl_FragCoord.y < 1.0) {
        color = vec4(raw,linear_z,radial,near_axial);
    } else {
        color = vec4(1.0 - exp(-0.04 * vec3(linear_z,radial,near_axial)), ndc_x);
    }
}
""")
program = g("CreateProgram",u)()
for sh in (vertex,fragment): g("AttachShader",None,u,u)(program,sh)
g("LinkProgram",None,u)(program)
success=i()
g("GetProgramiv",None,u,u,p)(program,0x8B82,C.byref(success))
assert success.value
g("UseProgram",None,u)(program)
tex, fb = u(),u()
g("GenTextures",None,i,p)(1,C.byref(tex))
g("BindTexture",None,u,u)(0x0DE1,tex)
g("TexStorage2D",None,u,i,u,i,i)(0x0DE1,1,0x8814,W,H) # RGBA32F
g("GenFramebuffers",None,i,p)(1,C.byref(fb))
g("BindFramebuffer",None,u,u)(0x8D40,fb)
g("FramebufferTexture2D",None,u,u,u,u,i)(0x8D40,0x8CE0,0x0DE1,tex,0)
assert g("CheckFramebufferStatus",u,u)(0x8D40)==0x8CD5
g("DrawArrays",None,u,i,i)(4,0,3)
read = g("ReadPixels",None,i,i,i,i,u,u,p)
out = (C.c_float * (W * H * 4))()
read(0,0,W,H,0x1908,0x1406,C.byref(out))
assert g("GetError",u)() == 0
print("case,raw,axis_m,radial_m,near_axis_m,axis_fog,radial_fog,near_axis_fog,ndc_x")
labels = ("center_20","yaw30","yaw40","near1","closer_12")
for k,label in enumerate(labels):
    row = tuple(out[4*k:4*k+4]) + tuple(out[4*(W+k):4*(W+k)+4])
    assert all(abs(v)<1e3 for v in row)
    print(label + "," + ",".join(f"{v:.6f}" for v in row))
assert abs(out[2]-out[10]) < 1e-5
assert abs(out[2]-out[14]) < 1e-5 and out[12] > 10*out[0]-1e-6
assert abs(out[18]-12) < 1e-5
