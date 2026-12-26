// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Cards/BaseDissolve" {
    Properties {
        [NoScaleOffset] _MainTex ("MainTex", 2D) = "white" {}
        [PerRendererData] _OverrideST ("MainTex ST", Vector) = (1,1,0,0)
        _Dissolve ("Dissolve", 2D) = "white" {}
        _DissolveProgress ("Progress", Range(0,1)) = 0
        _DissolveRamp ("DissolveRamp", 2D) = "black" {}
        _OutlineColor ("OutlineColor", Color) = (0.5,0.5,0.5,1)
    }
    SubShader {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _OverrideST;
        sampler2D _Dissolve; float4 _Dissolve_ST;
        float _DissolveProgress;
        sampler2D _DissolveRamp; float4 _DissolveRamp_ST;
        float4 _OutlineColor;
        #include "../CardVertex.cginc"
        ENDCG
        Pass {
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = tex2D(_MainTex, i.uv * _OverrideST.xy + _OverrideST.zw);
                float left = TEX(_Dissolve, i.uv).r - _DissolveProgress;
                clip(left);
                float edge = 1 - saturate(left * 10);
                c.rgb += tex2D(_DissolveRamp, float2(1 - edge, 0.5)).rgb * _OutlineColor.rgb * edge * step(0.001, _DissolveProgress);
                return float4(c.rgb, 1);
            }
            ENDCG
        }
    }
}
