// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Effects/ImageLayerShaderFakeLight" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintMainTex ("MainTex Tint Color", Color) = (0.5, 0.5, 0.5, 1)
        _Light ("Light", 2D) = "white" {}
        _LightMask ("LightMask", 2D) = "white" {}
        _TintColor ("Tint Color", Color) = (1,1,1,1)
        _LightIntensity ("LightIntensity", Float) = 1
        _Turbulence ("_Turbulence", 2D) = "white" {}
        _Speed ("Speed", Float) = 1
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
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
        float4 _TintColor;
        float _LightIntensity;
        sampler2D _Turbulence; float4 _Turbulence_ST;
        float _Speed;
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
                float2 flow = i.uv + _Time.y * _Speed * float2(0.05, 0.03);
                float flicker = TEX(_Turbulence, flow).r;
                float4 c = TEX(_MainTex, i.uv);
                c.rgb *= _TintMainTex.rgb * 2;
                c.rgb += TEX(_Light, i.uv).rgb * TEX(_LightMask, i.uv).r * _TintColor.rgb * flicker * _LightIntensity;
                return float4(c.rgb, c.a * i.color.a);
            }
            ENDCG
        }
    }
}
