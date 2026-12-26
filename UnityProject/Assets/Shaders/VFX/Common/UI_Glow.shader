// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "UI/UIGlow" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _UVNoise ("UVNoise", 2D) = "white" {}
        _Distortion ("Distortion", Float) = 0
        _DistortionSpeed ("DistortionSpeed", Float) = 0
        _SmokeGlow ("SmokeGlow", 2D) = "white" {}
        _TintColor ("TintColor", Color) = (1,0,0,1)
        _Alpha ("Alpha", Range(0, 1)) = 1
        _UIFade ("UIFade", Range(0, 1)) = 0
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _UVNoise; float4 _UVNoise_ST;
        float _Distortion;
        float _DistortionSpeed;
        sampler2D _SmokeGlow; float4 _SmokeGlow_ST;
        float4 _TintColor;
        float _Alpha;
        float _UIFade;
        float _Cutoff;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float2 shake = (TEX(_UVNoise, i.uv + _Time.y * _DistortionSpeed).rg - 0.5) * _Distortion;
                float shape = TEX(_MainTex, i.uv + shake).a * TEX(_SmokeGlow, i.uv + shake).r;
                return float4(_TintColor.rgb * i.color.rgb, shape * _TintColor.a * _Alpha * i.color.a * (1 - _UIFade));
            }
            ENDCG
        }
    }
}
