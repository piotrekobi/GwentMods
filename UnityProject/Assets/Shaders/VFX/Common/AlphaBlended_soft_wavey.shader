// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Common/AlphaBlended_soft_wavey" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        [MaterialToggle] _Usetextureoffset ("Use texture offset", Float) = 1
        _Offsettexture ("Offset texture", 2D) = "white" {}
        [MaterialToggle] _UseUorV ("Use U or V", Float) = 0
        _Timemultiplier ("Time multiplier", Float) = 1
        _Timeoffset ("Time offset", Float) = 0
        _Offsetamount ("Offset amount", Float) = 0.1
        _Wavelength ("Wave length", Float) = 1
        _UVmidpoint ("U/V midpoint", Float) = 0
        _Elementwidth ("Element width", Float) = 1
        _StartEndexponent ("Start/End exponent", Float) = 1
        _cutoff ("cutoff", Float) = 1
        [MaterialToggle] _VerticalHorizontal ("Vertical/Horizontal", Float) = 0
        _Texturespeed ("Texture speed", Float) = 0
        [MaterialToggle] _TextureUV ("Texture U/V", Float) = 0
        [MaterialToggle] _VColorOn ("VColor On", Float) = 0
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float _Usetextureoffset;
        sampler2D _Offsettexture; float4 _Offsettexture_ST;
        float _UseUorV;
        float _Timemultiplier;
        float _Timeoffset;
        float _Offsetamount;
        float _Wavelength;
        float _UVmidpoint;
        float _Elementwidth;
        float _StartEndexponent;
        float _cutoff;
        float _VerticalHorizontal;
        float _Texturespeed;
        float _TextureUV;
        float _VColorOn;
        float _Cutoff;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            Cull Off
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float along = _UseUorV > 0.5 ? i.uv.y : i.uv.x;
                float2 uv = i.uv + _Time.y * _Texturespeed * (_TextureUV > 0.5 ? float2(0, 1) : float2(1, 0));
                float bend = Wave(along, _Wavelength, _Time.y * _Timemultiplier + _Timeoffset) * _Offsetamount;
                bend *= FromMidpoint(along, _UVmidpoint, _Elementwidth, _StartEndexponent);
                bend *= _Usetextureoffset > 0.5 ? TEX(_Offsettexture, i.uv).r : 1;
                uv += _VerticalHorizontal > 0.5 ? float2(bend, 0) : float2(0, bend);
                float4 c = TEX(_MainTex, uv);
                c *= _VColorOn > 0.5 ? i.color : 1;
                return float4(c.rgb, saturate(c.a * _cutoff));
            }
            ENDCG
        }
    }
}
