"""Minimal desktop GLSL diagnostic through Mesa EGL, no engine."""
import ctypes as C
import os
from pathlib import Path

os.environ.setdefault("EGL_PLATFORM", "surfaceless")
os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
os.environ.setdefault("MESA_SHADER_CACHE_DISABLE", "true")
E = C.CDLL("libEGL.so.1")
G = C.CDLL("libGL.so.1")
I, U, P, S = C.c_int, C.c_uint, C.c_void_p, C.c_char_p
def fn(lib, name, restype, *args):
    f = getattr(lib, name)
    f.restype, f.argtypes = restype, list(args)
    return f

display = fn(E, "eglGetDisplay", P, P)(None)
major, minor = I(), I()
assert display and fn(E, "eglInitialize", U, P, P, P)(display, C.byref(major), C.byref(minor))
assert fn(E, "eglBindAPI", U, U)(0x30A2)   # EGL_OPENGL_API
def ints(*xs): return (I * len(xs))(*xs)

attrs = ints(0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3038)
cfg, n = P(), I()
assert fn(E,"eglChooseConfig",U,P,P,P,I,P)(display,attrs,C.byref(cfg),1,C.byref(n)) and n.value
surface = fn(E,"eglCreatePbufferSurface",P,P,P,P)(display,cfg,ints(0x3057,10,0x3056,1,0x3038))
ctx = fn(E,"eglCreateContext",P,P,P,P,P)(display,cfg,None,None)
assert surface and ctx and fn(E,"eglMakeCurrent",U,P,P,P,P)(display,surface,surface,ctx)
string = fn(G,"glGetString",S,U)
print("GL_RENDERER:", string(0x1F01).decode())
print("GL_VERSION:", string(0x1F02).decode())
fragment = Path(__file__).with_name("phase.frag").read_bytes()
def compile_shader(kind, code):
    s = fn(G,"glCreateShader",U,U)(kind)
    array = (S * 1)(code)
    fn(G,"glShaderSource",None,U,I,P,P)(s,1,array,None)
    fn(G,"glCompileShader",None,U)(s)
    ok = I()
    fn(G,"glGetShaderiv",None,U,U,P)(s,0x8B81,C.byref(ok))
    buf = C.create_string_buffer(2048)
    fn(G,"glGetShaderInfoLog",None,U,I,P,P)(s,len(buf),None,buf)
    assert ok.value, buf.value
    return s

p = fn(G,"glCreateProgram",U)()
for kind,code in [(0x8B31,b"#version 120\nvoid main(){gl_Position=gl_Vertex;}"),(0x8B30,fragment)]:
    fn(G,"glAttachShader",None,U,U)(p,compile_shader(kind,code))
fn(G,"glLinkProgram",None,U)(p)
status = I()
fn(G,"glGetProgramiv",None,U,U,P)(p,0x8B82,C.byref(status))
assert status.value
fn(G,"glUseProgram",None,U)(p)
fn(G,"glViewport",None,I,I,I,I)(0,0,10,1)
fn(G,"glDisable",None,U)(0x0BD0)    # GL_DITHER
fn(G,"glBegin",None,U)(0x0005)    # GL_TRIANGLE_STRIP
glv = fn(G,"glVertex2f",None,C.c_float,C.c_float)
for xy in [(-1,-1),(1,-1),(-1,1),(1,1)]: glv(*xy)
fn(G,"glEnd",None)()
pixels = (C.c_ubyte * 40)()
fn(G,"glReadPixels",None,I,I,I,I,U,U,P)(0,0,10,1,0x1908,0x1401,pixels)
names = ["wall_edge", "closed_ref_edge", "wrong_open_ref_edge", "live_mid_closed",
         "live_mid_open", "closed_ref_open_mid", "door_b_ref_mid", "local_reset_mid",
         "axis_live_open", "axis_ref_open"]
expected = [17,17,170,221,170,221,72,51,(255,0,0),(0,255,0)]
for j,(name,ideal) in enumerate(zip(names,expected)):
    rgb = tuple(pixels[4*j:4*j+3])
    ideal = ideal if isinstance(ideal,tuple) else (ideal,)*3
    assert all(abs(a-b) <= 1 for a,b in zip(rgb,ideal)), (name,rgb,ideal)
    print(name, *rgb)
assert fn(G,"glGetError",U)() == 0
print("PASS")
