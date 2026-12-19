// Generated for exhibition 2 from glass-wave-model and glass-wave-renderer.
// Center sweep adapted from Distortion Waves 0.1.0 by Jakub Antalik.
// MIT License. Copyright (c) 2026 Jakub Antalik.
// Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
// associated documentation files (the "Software"), to deal in the Software without restriction,
// including without limitation the rights to use, copy, modify, merge, publish, distribute,
// sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is
// furnished to do so, subject to the following conditions: The above copyright notice and this
// permission notice shall be included in all copies or substantial portions of the Software.
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT
// NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
// NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
// DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
// OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
vec3 sHue(float i,bool green) {
    if(i<0.5) return green?vec3(0.69010981,-0.17222609,0.14282513):vec3(0.57570024,-0.03905196,-0.22990832);
    if(i<1.5) return green?vec3(0.85164629,-0.14614059,0.13905484):vec3(0.72249654,-0.04510996,-0.14118786);
    if(i<2.5) return green?vec3(0.58862899,-0.13939524,0.07879638):vec3(0.42646081,-0.02349816,-0.19570632);
    if(i<3.5) return green?vec3(0.93224003,-0.11041679,0.13666510):vec3(0.92669935,-0.01114578,-0.03446377);
    if(i<4.5) return green?vec3(0.69010981,-0.17222609,0.14282513):vec3(0.57570024,-0.03905196,-0.22990832);
    if(i<5.5) return green?vec3(0.89133801,-0.12901364,0.13786826):vec3(0.82116553,-0.02949391,-0.08752779);
    return green?vec3(0.63743150,-0.16200759,0.12092752):vec3(0.50199287,-0.03140220,-0.21316875);
}
vec3 sRimSeed(float i) {
    if(i<0.5) return vec3(0.90450576,0.38396753,0.52184952);
    if(i<1.5) return vec3(0.81595351,0.46667321,0.11407973);
    if(i<2.5) return vec3(0.53022310,0.28499110,0.26890577);
    if(i<3.5) return vec3(0.55147393,0.60233664,0.27429804);
    if(i<4.5) return vec3(0.24263364,0.61077645,0.68468058);
    if(i<5.5) return vec3(0.15998246,0.82263500,0.69814050);
    return vec3(0.00094980,0.74996844,0.67450759);
}
vec3 sLabToRgb(vec3 c) {
  float l = c.x + 0.3963377774 * c.y + 0.2158037573 * c.z;
  float m = c.x - 0.1055613458 * c.y - 0.0638541728 * c.z;
  float s = c.x - 0.0894841775 * c.y - 1.2914855480 * c.z;
  l = l * l * l; m = m * m * m; s = s * s * s;
  vec3 lin = clamp(vec3(
    4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
    -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
  ), 0.0, 1.0);
  return mix(12.92 * lin, 1.055 * pow(lin, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), lin));
}
