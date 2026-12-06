package com.adam.shen.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.File
import java.util.Date
import java.util.concurrent.TimeUnit

/**
 * توافق المفاتيح المقاومة للكوانتم مع Sequoia (`sq`) — البرنامج اللي يقدر يفكها على الكمبيوتر (gpg لسه مبيدعمش
 * RFC 9980). بيتخطّى لوحده لو sq مش موجود أو متبني من غير دعم الكوانتم (لازم OpenSSL 3.5+).
 * مكان sq ممكن يتحدد بـ `SHEN_SQ`.
 */
class SqInteropTest {
    @get:Rule
    val tmp = TemporaryFolder()

    private val pgp = Pgp()
    private val sq = System.getenv("SHEN_SQ")?.ifEmpty { null } ?: "sq"
    private lateinit var home: File

    @Before
    fun setUp() {
        assumeTrue("sq with post-quantum support not installed", sqWithPq())
        home = tmp.newFolder("sq")
    }

    /** sq موجود ومتبني على OpenSSL (Sequoia بيدعم RFC 9980 مع OpenSSL بس). */
    private fun sqWithPq() = try {
        val p = ProcessBuilder(sq, "version").redirectErrorStream(true).start()
        val out = p.inputStream.readBytes().toString(Charsets.UTF_8)
        p.waitFor(10, TimeUnit.SECONDS) && p.exitValue() == 0 && "OpenSSL" in out
    } catch (e: Exception) {
        false
    }

    private class Result(val code: Int, val out: ByteArray, val err: String)

    private fun file(name: String, data: ByteArray) = File(tmp.root, name).apply { writeBytes(data) }

    private fun sq(vararg args: String, input: ByteArray = ByteArray(0), pass: String? = null): Result {
        val cmd = mutableListOf(sq, "--home", home.path, "--batch")
        if (pass != null) cmd += listOf("--password-file", file("pass.txt", pass.toByteArray()).path)
        cmd += args
        val p = ProcessBuilder(cmd).start()
        val errBuf = ByteArrayOutputStream()
        val errThread = Thread { p.errorStream.copyTo(errBuf) }.apply { start() }
        p.outputStream.use { it.write(input) }
        val out = p.inputStream.readBytes()
        p.waitFor(60, TimeUnit.SECONDS)
        errThread.join()
        return Result(p.exitValue(), out, errBuf.toString())
    }

    private fun shenKey(pass: String) =
        pgp.generate("Shen PQ <shen@example.org>", pass, KeyAlgo.PQ, Date(System.currentTimeMillis() + 86_400_000L * 365))

    @Test
    fun sqDecryptsAndVerifiesWhatShenMakes() {
        val key = shenKey("shen pass")
        // المفتاح السري زي ما شِن بيصدّره (لسه بكلمة سره)
        val keyFile = file("shen-key.asc", pgp.armor(key).toByteArray())
        val certFile = file("shen-cert.asc", pgp.armor(pgp.publicPart(key)).toByteArray())
        val msg = "مرحبا من شِن\nhello from Shen\n".toByteArray()

        val ct = ByteArrayOutputStream()
        pgp.encrypt(ByteArrayInputStream(msg), ct, listOf(pgp.publicPart(key)), key, "shen pass", armor = true, fileName = "note.txt")
        val dec = sq("decrypt", "--recipient-file", keyFile.path, "--signer-file", certFile.path, input = ct.toByteArray(), pass = "shen pass")
        assertEquals(dec.err, 0, dec.code)
        assertTrue(msg.contentEquals(dec.out))
        // رسالة لمفتاح مقاوم بس: SEIPDv2 بـ AES-256
        assertTrue(dec.err, dec.err.contains("AES-256"))

        val detached = ByteArrayOutputStream()
        pgp.sign(ByteArrayInputStream(msg), detached, key, "shen pass", SignMode.DETACHED, armor = true)
        val v = sq("verify", "--signer-file", certFile.path, "--signature-file", file("m.sig", detached.toByteArray()).path, file("m.txt", msg).path)
        assertEquals(v.err, 0, v.code)

        val clear = ByteArrayOutputStream()
        pgp.sign(ByteArrayInputStream(msg), clear, key, "shen pass", SignMode.CLEAR, armor = true)
        val v2 = sq("verify", "--cleartext", "--signer-file", certFile.path, input = clear.toByteArray())
        assertEquals(v2.err, 0, v2.code)
    }

    @Test
    fun shenReadsWhatSqMakes() {
        // مفتاح من sq بنفس شكل مفتاح شِن: v4 و ML-KEM-768+X25519
        val keyFile = File(tmp.root, "sq-key.asc")
        val gen = sq(
            "key", "generate", "--own-key", "--without-password", "--userid", "SQ User <sq@example.org>",
            "--profile", "rfc4880", "--encryption-algorithm", "mlkem768-x25519",
            "--output", keyFile.path, "--rev-cert", File(tmp.root, "sq-rev.asc").path,
        )
        assertEquals(gen.err, 0, gen.code)
        val sqKey = pgp.parseKey(keyFile.readBytes())
        val sqCert = pgp.publicPart(sqKey)
        val s = pgp.summary(sqCert)
        assertEquals(true, s["pq"])
        assertEquals(true, s["canEncrypt"])
        val certFile = file("sq-cert.asc", pgp.armor(sqCert).toByteArray())

        val shen = shenKey("shen pass")
        val shenCertFile = file("shen-cert.asc", pgp.armor(pgp.publicPart(shen)).toByteArray())
        val msg = "from sq".toByteArray()

        // sq يشفّر لشِن ويوقّع ← شِن يفك ويتحقق
        val ct = sq("encrypt", "--for-file", shenCertFile.path, "--signer-file", keyFile.path, input = msg)
        assertEquals(ct.err, 0, ct.code)
        val out = ByteArrayOutputStream()
        val r = pgp.decrypt(ByteArrayInputStream(ct.out), out, listOf(shen to "shen pass"), null, listOf(sqCert))
        assertTrue(msg.contentEquals(out.toByteArray()))
        assertEquals(SigStatus.GOOD, r.signatures.single().status)

        // شِن يشفّر لمفتاح sq ← sq يفك
        val ct2 = ByteArrayOutputStream()
        pgp.encrypt(ByteArrayInputStream(msg), ct2, listOf(sqCert), shen, "shen pass", armor = true, fileName = null)
        val d = sq("decrypt", "--recipient-file", keyFile.path, "--signer-file", shenCertFile.path, input = ct2.toByteArray())
        assertEquals(d.err, 0, d.code)
        assertTrue(msg.contentEquals(d.out))
        // مفتاح sq مفيهوش تفضيلات AEAD، بس المستلم مقاوم للكوانتم ← AES-256 (RFC 9980)
        assertTrue(d.err, d.err.contains("AES-256"))

        // توقيع منفصل من sq
        val det = sq("sign", "--signer-file", keyFile.path, "--signature-file", File(tmp.root, "x.sig").path, file("x.txt", msg).path)
        assertEquals(det.err, 0, det.code)
        val sigs = pgp.verify(ByteArrayInputStream(msg), null, File(tmp.root, "x.sig").inputStream(), listOf(sqCert))
        assertEquals(SigStatus.GOOD, sigs.single().status)
    }
}
