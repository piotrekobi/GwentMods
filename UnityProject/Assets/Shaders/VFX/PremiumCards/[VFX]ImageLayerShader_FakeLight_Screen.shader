// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Effects/ImageLayerShaderFakeLightScreen" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _Light ("Light", 2D) = "white" {}
        _LightIntensity ("LightIntensity", Float) = 1
        _Turbulence ("_Turbulence", 2D) = "white" {}
        _Speed ("Speed", Float) = 1
        _TintColor ("TintColor", Color) = (1,1,1,1)
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _Light; float4 _Light_ST;
        float _LightIntensity;
        sampler2D _Turbulence; float4 _Turbulence_ST;
        float _Speed;
        float4 _TintColor;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend One One
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float2 flow = i.uv + _Time.y * _Speed * float2(0.05, 0.03);
                float flicker = TEX(_Turbulence, flow).r;
                float4 c = TEX(_MainTex, i.uv);
                return float4(c.rgb * c.a * TEX(_Light, i.uv).rgb * _TintColor.rgb * flicker * _LightIntensity * i.color.a, 1);
            }
            ENDCG
        }
    }
}
