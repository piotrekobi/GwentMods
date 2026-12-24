using System.Runtime.InteropServices;
using System.Text;

namespace Premiumify;

/// <summary>
/// Lightweight WinMM PCM WAV looping player for custom premium card inspection audio.
/// Works independently of Gwent's Wwise engine and Unity's disabled AudioManager,
/// requiring zero external audio dependencies or Wwise Authoring installation.
/// </summary>
internal static class CustomAudioPlayer
{
    private const uint WAVE_MAPPER = 0xFFFFFFFFu;
    private const uint CALLBACK_NULL = 0x00000000u;
    private const uint WHDR_BEGINLOOP = 0x00000004u;
    private const uint WHDR_ENDLOOP = 0x00000008u;

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    private struct WAVEFORMATEX
    {
        public ushort wFormatTag;
        public ushort nChannels;
        public uint nSamplesPerSec;
        public uint nAvgBytesPerSec;
        public ushort nBlockAlign;
        public ushort wBitsPerSample;
        public ushort cbSize;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct WAVEHDR
    {
        public IntPtr lpData;
        public uint dwBufferLength;
        public uint dwBytesRecorded;
        public IntPtr dwUser;
        public uint dwFlags;
        public uint dwLoops;
        public IntPtr lpNext;
        public IntPtr reserved;
    }

    [DllImport("winmm.dll")]
    private static extern int waveOutOpen(
        out IntPtr phwo,
        uint uDeviceID,
        ref WAVEFORMATEX pwfx,
        IntPtr dwCallback,
        IntPtr dwInstance,
        uint fdwOpen);

    [DllImport("winmm.dll")]
    private static extern int waveOutClose(IntPtr hwo);

    [DllImport("winmm.dll")]
    private static extern int waveOutPrepareHeader(IntPtr hwo, IntPtr pwh, uint cbwh);

    [DllImport("winmm.dll")]
    private static extern int waveOutUnprepareHeader(IntPtr hwo, IntPtr pwh, uint cbwh);

    [DllImport("winmm.dll")]
    private static extern int waveOutWrite(IntPtr hwo, IntPtr pwh, uint cbwh);

    [DllImport("winmm.dll")]
    private static extern int waveOutReset(IntPtr hwo);

    [DllImport("winmm.dll")]
    private static extern int waveOutSetVolume(IntPtr hwo, uint dwVolume);

    private sealed class PcmWaveData
    {
        public WAVEFORMATEX Format;
        public byte[] PcmBytes = Array.Empty<byte>();
    }

    private static readonly object SyncLock = new();
    private static readonly Dictionary<int, PcmWaveData> PreloadedWaves = new();
    private static readonly Dictionary<int, PcmWaveData> PreloadedIntroWaves = new();

    private static IntPtr _hWaveOut = IntPtr.Zero;
    private static IntPtr _hdrIntroPtr = IntPtr.Zero;
    private static IntPtr _hdrPtr = IntPtr.Zero;
    private static GCHandle _pcmIntroPin;
    private static GCHandle _pcmPin;
    private static bool _hasPinnedIntroPcm = false;
    private static bool _hasPinnedPcm = false;
    private static int _playingArtId = -1;
    private static float _volume = -1f;

    internal static bool IsPlaying
    {
        get
        {
            lock (SyncLock)
                return _playingArtId >= 0 && _hWaveOut != IntPtr.Zero;
        }
    }

    internal static bool Preload(int artId, string wavPath, out string error, bool isIntro = false)
    {
        error = null;
        try
        {
            if (string.IsNullOrEmpty(wavPath) || !File.Exists(wavPath))
            {
                error = "File not found";
                return false;
            }

            byte[] raw = File.ReadAllBytes(wavPath);
            if (!TryParseWav(raw, out var wave, out error))
                return false;

            lock (SyncLock)
            {
                if (isIntro)
                    PreloadedIntroWaves[artId] = wave;
                else
                    PreloadedWaves[artId] = wave;
            }
            return true;
        }
        catch (Exception ex)
        {
            error = ex.Message;
            return false;
        }
    }

    internal static bool PlayIntroThenLoop(int artId, string introWavPath, string loopWavPath, float volume01 = 0.65f)
    {
        lock (SyncLock)
        {
            if (!PreloadedIntroWaves.TryGetValue(artId, out var introWave))
            {
                if (!Preload(artId, introWavPath, out _, isIntro: true))
                    return PlayLoop(artId, loopWavPath, volume01);
                introWave = PreloadedIntroWaves[artId];
            }

            if (!PreloadedWaves.TryGetValue(artId, out var loopWave))
            {
                if (!Preload(artId, loopWavPath, out _, isIntro: false))
                    return false;
                loopWave = PreloadedWaves[artId];
            }

            if (introWave.Format.nSamplesPerSec != loopWave.Format.nSamplesPerSec
                || introWave.Format.nChannels != loopWave.Format.nChannels
                || introWave.Format.wBitsPerSample != loopWave.Format.wBitsPerSample)
            {
                return PlayLoop(artId, loopWavPath, volume01);
            }

            StopInternal();

            WAVEFORMATEX fmt = loopWave.Format;
            int openRes = waveOutOpen(out _hWaveOut, WAVE_MAPPER, ref fmt, IntPtr.Zero, IntPtr.Zero, CALLBACK_NULL);
            if (openRes != 0 || _hWaveOut == IntPtr.Zero)
            {
                _hWaveOut = IntPtr.Zero;
                return false;
            }

            _volume = -1f;
            SetVolume(volume01);

            _pcmIntroPin = GCHandle.Alloc(introWave.PcmBytes, GCHandleType.Pinned);
            _hasPinnedIntroPcm = true;
            _pcmPin = GCHandle.Alloc(loopWave.PcmBytes, GCHandleType.Pinned);
            _hasPinnedPcm = true;

            uint hdrSize = (uint)Marshal.SizeOf<WAVEHDR>();

            var hdrIntro = new WAVEHDR
            {
                lpData = _pcmIntroPin.AddrOfPinnedObject(),
                dwBufferLength = (uint)introWave.PcmBytes.Length,
                dwFlags = 0,
                dwLoops = 0,
            };
            _hdrIntroPtr = Marshal.AllocHGlobal((int)hdrSize);
            Marshal.StructureToPtr(hdrIntro, _hdrIntroPtr, false);

            var hdrLoop = new WAVEHDR
            {
                lpData = _pcmPin.AddrOfPinnedObject(),
                dwBufferLength = (uint)loopWave.PcmBytes.Length,
                dwFlags = WHDR_BEGINLOOP | WHDR_ENDLOOP,
                dwLoops = 0xFFFFFFFFu,
            };
            _hdrPtr = Marshal.AllocHGlobal((int)hdrSize);
            Marshal.StructureToPtr(hdrLoop, _hdrPtr, false);

            int p1 = waveOutPrepareHeader(_hWaveOut, _hdrIntroPtr, hdrSize);
            int p2 = p1 == 0 ? waveOutPrepareHeader(_hWaveOut, _hdrPtr, hdrSize) : p1;
            int w1 = p2 == 0 ? waveOutWrite(_hWaveOut, _hdrIntroPtr, hdrSize) : p2;
            int w2 = w1 == 0 ? waveOutWrite(_hWaveOut, _hdrPtr, hdrSize) : w1;
            if (w2 != 0)
            {
                StopInternal();
                return false;
            }

            _playingArtId = artId;
            return true;
        }
    }

    internal static bool PlayLoop(int artId, string fallbackPath, float volume01 = 0.65f)
    {
        lock (SyncLock)
        {
            if (_playingArtId == artId && _hWaveOut != IntPtr.Zero)
                return true;

            if (!PreloadedWaves.TryGetValue(artId, out var wave))
            {
                if (!Preload(artId, fallbackPath, out _))
                    return false;
                wave = PreloadedWaves[artId];
            }

            StopInternal();

            WAVEFORMATEX fmt = wave.Format;
            int openRes = waveOutOpen(out _hWaveOut, WAVE_MAPPER, ref fmt, IntPtr.Zero, IntPtr.Zero, CALLBACK_NULL);
            if (openRes != 0 || _hWaveOut == IntPtr.Zero)
            {
                _hWaveOut = IntPtr.Zero;
                return false;
            }

            _volume = -1f;
            SetVolume(volume01);

            _pcmPin = GCHandle.Alloc(wave.PcmBytes, GCHandleType.Pinned);
            _hasPinnedPcm = true;

            var hdr = new WAVEHDR
            {
                lpData = _pcmPin.AddrOfPinnedObject(),
                dwBufferLength = (uint)wave.PcmBytes.Length,
                dwFlags = WHDR_BEGINLOOP | WHDR_ENDLOOP,
                dwLoops = 0xFFFFFFFFu,
            };

            uint hdrSize = (uint)Marshal.SizeOf<WAVEHDR>();
            _hdrPtr = Marshal.AllocHGlobal((int)hdrSize);
            Marshal.StructureToPtr(hdr, _hdrPtr, false);

            int prepRes = waveOutPrepareHeader(_hWaveOut, _hdrPtr, hdrSize);
            int writeRes = prepRes == 0 ? waveOutWrite(_hWaveOut, _hdrPtr, hdrSize) : prepRes;
            if (writeRes != 0)
            {
                StopInternal();
                return false;
            }

            _playingArtId = artId;
            return true;
        }
    }

    internal static void SetVolume(float volume01)
    {
        lock (SyncLock)
        {
            if (_hWaveOut == IntPtr.Zero || _volume == volume01) return;
            _volume = volume01;
            uint channel = (uint)Math.Round(Math.Clamp(volume01, 0f, 1f) * 65535f);
            waveOutSetVolume(_hWaveOut, (channel << 16) | channel);
        }
    }

    internal static void Stop(int artId = -1)
    {
        lock (SyncLock)
        {
            if (artId >= 0 && _playingArtId != artId)
                return;
            StopInternal();
        }
    }

    internal static void ClearCache()
    {
        lock (SyncLock)
        {
            StopInternal();
            PreloadedWaves.Clear();
            PreloadedIntroWaves.Clear();
        }
    }

    private static void StopInternal()
    {
        if (_hWaveOut != IntPtr.Zero)
        {
            try { waveOutReset(_hWaveOut); } catch { }
            if (_hdrIntroPtr != IntPtr.Zero)
            {
                try { waveOutUnprepareHeader(_hWaveOut, _hdrIntroPtr, (uint)Marshal.SizeOf<WAVEHDR>()); } catch { }
            }
            if (_hdrPtr != IntPtr.Zero)
            {
                try { waveOutUnprepareHeader(_hWaveOut, _hdrPtr, (uint)Marshal.SizeOf<WAVEHDR>()); } catch { }
            }
            try { waveOutClose(_hWaveOut); } catch { }
            _hWaveOut = IntPtr.Zero;
        }

        if (_hdrIntroPtr != IntPtr.Zero)
        {
            Marshal.FreeHGlobal(_hdrIntroPtr);
            _hdrIntroPtr = IntPtr.Zero;
        }

        if (_hdrPtr != IntPtr.Zero)
        {
            Marshal.FreeHGlobal(_hdrPtr);
            _hdrPtr = IntPtr.Zero;
        }

        if (_hasPinnedIntroPcm)
        {
            try { _pcmIntroPin.Free(); } catch { }
            _hasPinnedIntroPcm = false;
        }

        if (_hasPinnedPcm)
        {
            try { _pcmPin.Free(); } catch { }
            _hasPinnedPcm = false;
        }

        _playingArtId = -1;
    }

    private static bool TryParseWav(byte[] raw, out PcmWaveData wave, out string error)
    {
        wave = null;
        error = null;
        if (raw == null || raw.Length < 44)
        {
            error = "WAV header too short";
            return false;
        }

        if (Encoding.ASCII.GetString(raw, 0, 4) != "RIFF" || Encoding.ASCII.GetString(raw, 8, 4) != "WAVE")
        {
            error = "Not a RIFF/WAVE file";
            return false;
        }

        bool hasFmt = false;
        WAVEFORMATEX fmt = default;
        byte[] pcmBytes = null;

        int pos = 12;
        while (pos + 8 <= raw.Length)
        {
            string chunkId = Encoding.ASCII.GetString(raw, pos, 4);
            int chunkSize = BitConverter.ToInt32(raw, pos + 4);
            pos += 8;
            if (chunkSize < 0 || pos + chunkSize > raw.Length)
                break;

            if (chunkId == "fmt " && chunkSize >= 16)
            {
                fmt.wFormatTag = BitConverter.ToUInt16(raw, pos);
                fmt.nChannels = BitConverter.ToUInt16(raw, pos + 2);
                fmt.nSamplesPerSec = BitConverter.ToUInt32(raw, pos + 4);
                fmt.nAvgBytesPerSec = BitConverter.ToUInt32(raw, pos + 8);
                fmt.nBlockAlign = BitConverter.ToUInt16(raw, pos + 12);
                fmt.wBitsPerSample = BitConverter.ToUInt16(raw, pos + 14);
                fmt.cbSize = 0;
                hasFmt = fmt.wFormatTag == 1; // PCM
            }
            else if (chunkId == "data" && chunkSize > 0)
            {
                pcmBytes = new byte[chunkSize];
                Buffer.BlockCopy(raw, pos, pcmBytes, 0, chunkSize);
            }

            pos += chunkSize + (chunkSize & 1); // RIFF word-aligned
        }

        if (!hasFmt || pcmBytes == null)
        {
            error = "Missing PCM fmt or data chunk";
            return false;
        }

        wave = new PcmWaveData { Format = fmt, PcmBytes = pcmBytes };
        return true;
    }
}
