// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/PremiumCards/AlphaCutoff_wavey" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _Offsettexturebluechannel ("Offset texture (blue channel)", 2D) = "white" {}
        [MaterialToggle] _UseUorV ("Use U or V", Float) = 0
        _Timemultiplier ("Time multiplier", Float) = 1
        _Timeoffset ("Time offset", Float) = 0
        _Offsetamount ("Offset amount", Float) = 0.1
        _Wavelength ("Wave length", Float) = 1
        [MaterialToggle] _VerticalHorizontalmovement ("Vertical/Horizontal movement", Float) = 0
        _AlphaCutoff ("AlphaCutoff", Float) = 0.5
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _Offsettexturebluechannel; float4 _Offsettexturebluechannel_ST;
        float _UseUorV;
        float _Timemultiplier;
        float _Timeoffset;
        float _Offsetamount;
        float _Wavelength;
        float _VerticalHorizontalmovement;
        float _AlphaCutoff;
        float _Cutoff;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Cull Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float along = _UseUorV > 0.5 ? i.uv.y : i.uv.x;
                float bend = Wave(along, _Wavelength, _Time.y * _Timemultiplier + _Timeoffset) * _Offsetamount * TEX(_Offsettexturebluechannel, i.uv).b;
                float4 c = TEX(_MainTex, i.uv + (_VerticalHorizontalmovement > 0.5 ? float2(bend, 0) : float2(0, bend)));
                clip(c.a - _AlphaCutoff);
                return float4(c.rgb, 1);
            }
            ENDCG
        }
    }
}
