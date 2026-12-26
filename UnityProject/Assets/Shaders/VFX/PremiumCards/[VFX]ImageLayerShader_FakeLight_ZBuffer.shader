// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Effects/ImageLayerShaderFakeLight_ZBuffer" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintMainTex ("MainTex Tint Color", Color) = (.5,.5,.5,1)
        _Light ("Light", 2D) = "white" {}
        _LightMask ("LightMask", 2D) = "white" {}
        _Turbulence ("_Turbulence", 2D) = "white" {}
        _TintColor ("Tint Color", Color) = (1,1,1,1)
        _LightIntensity ("LightIntensity", Float) = 1
        _Speed ("Speed", Float) = 1
        _TimeOffset ("TimeOffset", Float) = 0.5
        _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
        _Distortion ("UV Distortion Influence", Range(-0.1,0.1)) = 0
        _DistortionSize ("UV Distortion Size", Range(0,5)) = 0
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _TintMainTex;
        sampler2D _Light; float4 _Light_ST;
        sampler2D _LightMask; float4 _LightMask_ST;
        sampler2D _Turbulence; float4 _Turbulence_ST;
        float4 _TintColor;
        float _LightIntensity;
        float _Speed;
        float _TimeOffset;
        float _Cutoff;
        float _Distortion;
        float _DistortionSize;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            ZWrite On
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float t = _Time.y * _Speed + _TimeOffset;
                float2 shake = (tex2D(_Turbulence, i.uv * max(_DistortionSize, 0.001) + t * 0.05).rg - 0.5) * _Distortion;
                float4 c = TEX(_MainTex, i.uv + shake);
                clip(c.a - _Cutoff);
                c.rgb *= _TintMainTex.rgb * 2;
                c.rgb += TEX(_Light, i.uv).rgb * TEX(_LightMask, i.uv).r * _TintColor.rgb * TEX(_Turbulence, i.uv + t * 0.05).r * _LightIntensity;
                return float4(c.rgb, 1);
            }
            ENDCG
        }
    }
}
