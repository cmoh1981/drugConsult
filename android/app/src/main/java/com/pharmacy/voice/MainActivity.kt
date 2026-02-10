package com.pharmacy.voice

import android.Manifest
import android.content.pm.PackageManager
import android.media.MediaPlayer
import android.media.MediaRecorder
import android.os.Bundle
import android.util.Base64
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.util.UUID

class MainActivity : AppCompatActivity() {
    private val client = OkHttpClient()
    private val apiBase = "http://10.0.2.2:8080"
    private val sessionId = UUID.randomUUID().toString()

    private var recorder: MediaRecorder? = null
    private var audioFile: File? = null
    private var isRecording = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val input = findViewById<EditText>(R.id.input)
        val response = findViewById<TextView>(R.id.response)
        val status = findViewById<TextView>(R.id.status)
        val sendBtn = findViewById<Button>(R.id.sendBtn)
        val pttBtn = findViewById<Button>(R.id.pttBtn)
        val escalateBtn = findViewById<Button>(R.id.escalateBtn)

        ensureMicPermission()

        sendBtn.setOnClickListener {
            status.text = "전송 중..."
            val payload = JSONObject()
            payload.put("patient_text", input.text.toString())
            payload.put("session_id", sessionId)
            val body = payload.toString().toRequestBody("application/json".toMediaType())

            val request = Request.Builder()
                .url("$apiBase/chat")
                .post(body)
                .build()

            enqueueWithRetry(request, 1) { success, bodyText ->
                runOnUiThread {
                    if (!success) {
                        status.text = "전송 실패 (네트워크)"
                        return@runOnUiThread
                    }
                    status.text = "응답 수신"
                    try {
                        val obj = JSONObject(bodyText)
                        val reply = obj.getString("reply_text")
                        response.text = reply
                        requestTts(reply, status)
                    } catch (e: Exception) {
                        response.text = bodyText
                        requestTts(bodyText, status)
                    }
                }
            }
        }

        pttBtn.setOnClickListener {
            if (!isRecording) {
                startRecording(status)
                pttBtn.text = "녹음 중... (다시 눌러 종료)"
            } else {
                stopRecording(status)
                pttBtn.text = "눌러서 말하기"
                audioFile?.let { file ->
                    uploadAudio(file, status, input)
                }
            }
        }

        escalateBtn.setOnClickListener {
            status.text = "약사 연결 요청됨"
        }
    }

    private fun ensureMicPermission() {
        val granted = ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO)
        if (granted != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.RECORD_AUDIO), 1001)
        }
    }

    private fun startRecording(status: TextView) {
        val file = File(cacheDir, "ptt_${System.currentTimeMillis()}.m4a")
        audioFile = file
        recorder = MediaRecorder().apply {
            setAudioSource(MediaRecorder.AudioSource.MIC)
            setOutputFormat(MediaRecorder.OutputFormat.MPEG_4)
            setAudioEncoder(MediaRecorder.AudioEncoder.AAC)
            setOutputFile(file.absolutePath)
            prepare()
            start()
        }
        isRecording = true
        status.text = "녹음 중..."
    }

    private fun stopRecording(status: TextView) {
        recorder?.apply {
            stop()
            release()
        }
        recorder = null
        isRecording = false
        status.text = "녹음 종료, 전송 준비"
    }

    private fun uploadAudio(file: File, status: TextView, input: EditText) {
        status.text = "음성 전송 중..."
        val reqBody = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart("audio", file.name, file.asRequestBody("audio/mp4".toMediaType()))
            .build()

        val request = Request.Builder()
            .url("$apiBase/stt")
            .post(reqBody)
            .build()

        enqueueWithRetry(request, 1) { success, bodyText ->
            runOnUiThread {
                if (!success) {
                    status.text = "음성 인식 실패"
                    return@runOnUiThread
                }
                status.text = "음성 인식 완료"
                try {
                    val obj = JSONObject(bodyText)
                    input.setText(obj.getString("text"))
                } catch (e: Exception) {
                    input.setText(bodyText)
                }
            }
        }
    }

    private fun requestTts(text: String, status: TextView) {
        val payload = JSONObject().put("text", text)
        val body = payload.toString().toRequestBody("application/json".toMediaType())
        val request = Request.Builder()
            .url("$apiBase/tts")
            .post(body)
            .build()

        enqueueWithRetry(request, 1) { success, bodyText ->
            if (!success) {
                runOnUiThread { status.text = "음성 응답 실패" }
                return@enqueueWithRetry
            }
            try {
                val obj = JSONObject(bodyText)
                val audioB64 = obj.getString("audio_base64")
                val audioBytes = Base64.decode(audioB64, Base64.DEFAULT)
                val audioFile = File(cacheDir, "tts_${System.currentTimeMillis()}.wav")
                FileOutputStream(audioFile).use { it.write(audioBytes) }
                val player = MediaPlayer()
                player.setDataSource(audioFile.absolutePath)
                player.prepare()
                player.start()
                runOnUiThread { status.text = "음성 재생 중" }
            } catch (e: Exception) {
                runOnUiThread { status.text = "음성 응답 실패" }
            }
        }
    }

    private fun enqueueWithRetry(request: Request, retries: Int, cb: (Boolean, String) -> Unit) {
        client.newCall(request).enqueue(object : okhttp3.Callback {
            override fun onFailure(call: okhttp3.Call, e: java.io.IOException) {
                if (retries > 0) {
                    enqueueWithRetry(request, retries - 1, cb)
                } else {
                    cb(false, "")
                }
            }

            override fun onResponse(call: okhttp3.Call, res: okhttp3.Response) {
                val bodyText = res.body?.string().orEmpty()
                if (!res.isSuccessful) {
                    if (retries > 0) {
                        enqueueWithRetry(request, retries - 1, cb)
                    } else {
                        cb(false, bodyText)
                    }
                } else {
                    cb(true, bodyText)
                }
            }
        })
    }
}
