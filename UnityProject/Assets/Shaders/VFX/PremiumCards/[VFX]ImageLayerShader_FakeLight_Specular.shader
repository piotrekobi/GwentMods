// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Effects/ImageLayerShaderSpecular" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _Light ("Light", 2D) = "white" {}
        _LightIntensity ("LightIntensity", Float) = 1
        _Turbulence ("_Turbulence", 2D) = "white" {}
        _Speed ("Speed", Float) = -0.5
        _TimeOffset ("TimeOffset", Float) = 0.5
        _LightTint ("LightTint", Color) = (1,1,1,1)
        _SpecSharpness ("SpecSharpness", Float) = 1
        _SpecSize ("SpecSize", Float) = 0
        [MaterialToggle] _off_RG_on ("off_R - G_on", Float) = 0
        [MaterialToggle] _on_B ("on_B", Float) = 0
        _Move ("Move", Float) = 0
        _Displaceamount ("Displaceamount", Float) = 0
        _SpecRange ("SpecRange", Float) = 1
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _Light; float4 _Light_ST;
        float _LightIntensity;
        sampler2D _Turbulence; float4 _Turbulence_ST;
        float _Speed;
        float _TimeOffset;
        float4 _LightTint;
        float _SpecSharpness;
        float _SpecSize;
        float _off_RG_on;
        float _on_B;
        float _Move;
        float _Displaceamount;
        float _SpecRange;
        float _Cutoff;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float t = _Time.y * _Speed + _TimeOffset;
                float4 noise = TEX(_Turbulence, i.uv + float2(t * 0.05, 0));
                float n = _on_B > 0.5 ? noise.b : (_off_RG_on > 0.5 ? noise.g : noise.r);
                float4 c = TEX(_MainTex, i.uv + (n - 0.5) * _Displaceamount);
                clip(c.a - 0.5);
                float spec = pow(saturate(n + _SpecSize), max(_SpecSharpness, 0.01)) * _SpecRange;
                c.rgb += TEX(_Light, i.uv + float2(t * _Move, 0)).rgb * _LightTint.rgb * spec * _LightIntensity;
                return float4(c.rgb, 1);
            }
            ENDCG
        }
    }
}
