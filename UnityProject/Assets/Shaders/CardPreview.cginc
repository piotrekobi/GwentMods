// Shared by the preview shaders of the effects.
#ifndef CARD_PREVIEW_INCLUDED
#define CARD_PREVIEW_INCLUDED
#include "UnityCG.cginc"

#define TEX(picture, uv) tex2D(picture, (uv) * picture##_ST.xy + picture##_ST.zw)

struct CardInput {
    float4 vertex : POSITION;
    float2 uv : TEXCOORD0;
    float4 color : COLOR;
#ifdef CARD_UV2
    float2 uv2 : TEXCOORD1;
#endif
#ifdef CARD_NORMAL
    float3 normal : NORMAL;
#endif
};

struct CardPixel {
    float4 position : SV_POSITION;
    float2 uv : TEXCOORD0;
    float4 color : COLOR;
#ifdef CARD_UV2
    float2 uv2 : TEXCOORD1;
#endif
#ifdef CARD_NORMAL
    float3 normal : TEXCOORD2;   // as seen by the camera
#endif
};

// Moving wave from -1 to 1
float Wave(float along, float waves, float time) { return sin((along * waves + time) * 6.2831853); }

// 0 at the point that stays still, 1 at the end of the part
float FromMidpoint(float along, float middle, float width, float power) {
    return pow(saturate(abs(along - middle) / max(abs(width), 0.0001)), max(power, 0.0001));
}

float2 Rotate(float2 p, float angle) {
    float s, c;
    sincos(angle, s, c);
    return float2(p.x * c - p.y * s, p.x * s + p.y * c);
}

float3 Saturation(float3 color, float amount) { return lerp(Luminance(color).xxx, color, amount); }

// Movement of one vertex, stored as a color in a picture: one column per vertex, one row per moment
float3 VertexFrame(sampler2D frames, float column, float moment) {
    return tex2Dlod(frames, float4(column, frac(moment), 0, 0)).xyz * 2 - 1;
}
#endif
