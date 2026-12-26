// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Cards/UI/Front_Burn" {
    Properties {
        [NoScaleOffset] _MainTex ("MainTex", 2D) = "white" {}
        [PerRendererData] _OverrideST ("MainTex ST", Vector) = (1,1,0,0)
        _BannerTex ("BannerTex", 2D) = "black" {}
        [NoScaleOffset] _FrameTex ("FrameTex", 2D) = "black" {}
        [NoScaleOffset] _Mask ("Effect Mask", 2D) = "black" {}
        _Saturation ("Saturation", Range(0, 1)) = 1
        _Brightness ("Brightness", Range(0, 1)) = 1
        [Toggle(_FEATURE_A)] _PremiumShine ("Premium Shine", float) = 0
        _TintColor ("TintColor", Color) = (1,1,1,1)
        _DissolveMask ("DissolveMask", 2D) = "white" {}
        _EdgeMin ("EdgeMin", Float) = -15
        _EdgeMax ("EdgeMax", Float) = 15
        _PaperMin ("PaperMin", Float) = 0
        _PaperMax ("PaperMax", Float) = 1
        _SpeedU ("SpeedU", Float) = 0
        _SpeedV ("SpeedV", Float) = 0
        _SecondMask ("SecondMask", 2D) = "white" {}
        _SecondMaskMult ("SecondMaskMult", Float) = 1
        _DissolveColorRamp ("DissolveColorRamp", 2D) = "white" {}
        _ColorGRadInfluence ("ColorGRadInfluence", Range(0, 10)) = 1
        _BlackBurnInfluence ("BlackBurnInfluence", Float) = 0
        _Progress ("Progress", Range(0, 1)) = 0
        _OffsetTex ("OffsetTex", 2D) = "white" {}
        _SpeedHUE ("SpeedHUE", Float) = 0
        _OffsetMult ("OffsetMult", Float) = 0
        _BurnMaskInfl ("BurnMaskInfl", Float) = 0
        _BurnEdge ("BurnEdge", 2D) = "white" {}
        _EdgeColor ("EdgeColor", Color) = (0,0,0,1)
        _minRemap ("minRemap", Float) = 0
        _maxRemap ("maxRemap", Float) = 1
        _DissolveProgress ("DissolveProgress", Range(0, 1)) = 0
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Geometry" "RenderType"="Opaque" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _OverrideST;
        sampler2D _BannerTex; float4 _BannerTex_ST;
        sampler2D _FrameTex; float4 _FrameTex_ST;
        sampler2D _Mask; float4 _Mask_ST;
        float _Saturation;
        float _Brightness;
        float _PremiumShine;
        float4 _TintColor;
        sampler2D _DissolveMask; float4 _DissolveMask_ST;
        float _EdgeMin;
        float _EdgeMax;
        float _PaperMin;
        float _PaperMax;
        float _SpeedU;
        float _SpeedV;
        sampler2D _SecondMask; float4 _SecondMask_ST;
        float _SecondMaskMult;
        sampler2D _DissolveColorRamp; float4 _DissolveColorRamp_ST;
        float _ColorGRadInfluence;
        float _BlackBurnInfluence;
        float _Progress;
        sampler2D _OffsetTex; float4 _OffsetTex_ST;
        float _SpeedHUE;
        float _OffsetMult;
        float _BurnMaskInfl;
        sampler2D _BurnEdge; float4 _BurnEdge_ST;
        float4 _EdgeColor;
        float _minRemap;
        float _maxRemap;
        float _DissolveProgress;
        float _Cutoff;
        #include "../CardVertex.cginc"
        ENDCG
        Pass {
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float2 uv = i.uv * _OverrideST.xy + _OverrideST.zw;
                float4 c = tex2D(_MainTex, uv);
                float4 frame = TEX(_FrameTex, i.uv), banner = TEX(_BannerTex, i.uv);
                c.rgb = lerp(c.rgb, banner.rgb, banner.a);
                c.rgb = lerp(c.rgb, frame.rgb, frame.a);
                float burn = TEX(_DissolveMask, i.uv + _Time.y * float2(_SpeedU, _SpeedV)).r * TEX(_SecondMask, i.uv).r * _SecondMaskMult;
                float edge = saturate(lerp(_EdgeMin, _EdgeMax, burn));
                float paper = saturate(lerp(_PaperMin, _PaperMax, burn));
                clip(paper - 0.001);
                c.rgb = Saturation(c.rgb, _Saturation) * _Brightness * _TintColor.rgb;
                c.rgb = lerp(c.rgb, 0, saturate((1 - paper) * _BlackBurnInfluence));
                c.rgb += tex2D(_DissolveColorRamp, float2(edge, 0.5)).rgb * (1 - edge) * _ColorGRadInfluence;
                return float4(c.rgb, 1);
            }
            ENDCG
        }
    }
}
