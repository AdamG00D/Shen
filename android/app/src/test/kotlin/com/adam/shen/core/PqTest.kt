package com.adam.shen.core

import org.bouncycastle.openpgp.api.EncryptedDataPacketType
import org.bouncycastle.openpgp.api.MessageEncryptionMechanism
import org.bouncycastle.openpgp.api.OpenPGPCertificate
import org.bouncycastle.openpgp.api.OpenPGPKey
import org.bouncycastle.openpgp.api.OpenPGPKeyGenerator
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test
import org.pgpainless.decryption_verification.ConsumerOptions
import org.pgpainless.key.protection.SecretKeyRingProtector
import org.pgpainless.util.Passphrase
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.util.Date

/** المفاتيح المقاومة للكوانتم (RFC 9980: ML-KEM-768 + X25519). */
@Suppress("UNCHECKED_CAST")
class PqTest {
    private val pgp = Pgp()
    private val year = Date(System.currentTimeMillis() + 365L * 24 * 3600 * 1000)

    private fun pq(pass: String? = "correct horse", uid: String = "Alice <alice@example.org>", expires: Date? = year) =
        pgp.generate(uid, pass, KeyAlgo.PQ, expires)

    private fun classic(uid: String = "Carol <carol@example.org>") = pgp.generate(uid, null, KeyAlgo.CV25519, year)

    private fun expectErr(code: Err, block: () -> Unit) {
        try {
            block()
            fail("expected $code")
        } catch (e: CoreError) {
            assertEquals(code, e.code)
        }
    }

    private fun encrypt(data: ByteArray, to: List<OpenPGPCertificate>, signer: OpenPGPKey? = null, pass: String? = null): ByteArray {
        val out = ByteArrayOutputStream()
        pgp.encrypt(ByteArrayInputStream(data), out, to, signer, pass, armor = true, fileName = null)
        return out.toByteArray()
    }

    /** يفك ويرجّع (النص، طريقة التشفير اللي اتستخدمت). */
    private fun open(ct: ByteArray, key: OpenPGPKey, pass: String?): Pair<String, MessageEncryptionMechanism> {
        val protector = if (pass == null) SecretKeyRingProtector.unprotectedKeys() else SecretKeyRingProtector.unlockAnyKeyWith(Passphrase.fromPassword(pass))
        val s = pgp.api.processMessage().onInputStream(ByteArrayInputStream(ct)).withOptions(ConsumerOptions.get(pgp.api).addDecryptionKey(key, protector))
        val out = ByteArrayOutputStream()
        s.copyTo(out)
        s.close()
        return String(out.toByteArray()) to s.metadata.encryptionMechanism!!
    }

    private fun algos(c: OpenPGPCertificate) = (pgp.summary(c)["subkeys"] as List<Map<String, Any?>>).map { it["algo"] }

    @Test
    fun generatesAQuantumResistantV4Key() {
        val k = pq()
        val s = pgp.summary(k)
        assertEquals(true, s["pq"])
        assertEquals(4, s["version"])
        assertEquals(true, s["protected"])
        assertEquals(true, s["canEncrypt"])
        assertEquals(true, s["canSign"])
        assertEquals(true, s["canCertify"])
        assertEquals("Alice <alice@example.org>", s["primaryUid"])
        // مفتاح تشفير واحد بس، ومن ML-KEM — مفيش X25519 عادي جنبه يضعّف الرسالة
        assertEquals(listOf("Ed25519", "Ed25519", "ML-KEM-768+X25519"), algos(k))
        // الصلاحية اللي اختارها المستخدم مش الـ 5 سنين بتوع Bouncy Castle
        assertEquals(year.time / 1000, (s["expires"] as Long) / 1000)
        assertNull(pgp.summary(pq(pass = null, expires = null))["expires"])
        // SHA-512 الأول زي المفاتيح العادية (gpg مبيتحققش من توقيع بـ SHA3) — وبيفضل كده بعد التعديل
        assertEquals(org.pgpainless.algorithm.HashAlgorithm.SHA512, pgp.api.inspect(k).preferredHashAlgorithms!!.first())
        val edited = pgp.setExpiry(pgp.addUserId(k, "correct horse", "A2 <a2@example.org>"), "correct horse", null)
        assertEquals(org.pgpainless.algorithm.HashAlgorithm.SHA512, pgp.api.inspect(edited).preferredHashAlgorithms!!.first())
        assertFalse(pgp.api.inspect(edited).preferredHashAlgorithms!!.any { it.name.startsWith("SHA3_") })
        // كل مفتاح فرعي بـ salt لوحده
        val salts = k.pgpSecretKeyRing.secretKeys.asSequence().map { Bytes.hex(it.s2K.iv) }.toList()
        assertEquals(salts.size, salts.toSet().size)
        assertFalse(pgp.summary(classic())["pq"] as Boolean)
        // بعد ما يتخزن ويتقري تاني
        assertEquals(true, pgp.summary(pgp.parseKey(pgp.encode(k)))["pq"])
        assertEquals(true, pgp.summary(pgp.parseCert(pgp.armor(pgp.publicPart(k)).toByteArray()))["pq"])
    }

    @Test
    fun messageToPqKeysOnlyIsSeipdV2WithAes256() {
        val alice = pq()
        val bob = pq(pass = "bob pass 123", uid = "Bob <bob@example.org>")
        val ct = encrypt("سر".toByteArray(), listOf(pgp.publicPart(alice), pgp.publicPart(bob)), alice, "correct horse")
        for ((k, p) in listOf(alice to "correct horse", bob to "bob pass 123")) {
            val (text, mech) = open(ct, k, p)
            assertEquals("سر", text)
            assertEquals(EncryptedDataPacketType.SEIPDv2, mech.mode)
            assertEquals(9, mech.symmetricKeyAlgorithm) // AES-256
        }
        // والتوقيع (Ed25519) بيتحقق عادي
        val out = ByteArrayOutputStream()
        val r = pgp.decrypt(ByteArrayInputStream(ct), out, listOf(bob to "bob pass 123"), null, listOf(pgp.publicPart(alice)))
        assertEquals(SigStatus.GOOD, r.signatures.single().status)
        assertEquals(pgp.fingerprint(bob), r.decryptedWith)
    }

    @Test
    fun mixedMessageStaysReadableByOrdinaryKeys() {
        val alice = pq(pass = null)
        val carol = classic()
        val ct = encrypt("hi".toByteArray(), listOf(pgp.publicPart(alice), pgp.publicPart(carol)))
        for (k in listOf(alice, carol)) {
            val (text, mech) = open(ct, k, null)
            assertEquals("hi", text)
            // SEIPDv1 اللي gpg / كيلوباترا بيفهموه، بس برضه AES-256
            assertEquals(EncryptedDataPacketType.SEIPDv1, mech.mode)
            assertEquals(9, mech.symmetricKeyAlgorithm)
        }
    }

    @Test
    fun certWithOrdinaryAndPqSubkeysGetsOnlyThePqOne() {
        // شهادة فيها مفتاح X25519 عادي ومفتاح ML-KEM مع بعض (زي اللي بيعملها sq / بعض الناس بإيديهم)
        val both = OpenPGPKeyGenerator(pgp.api.implementation, 4, false, Date())
            .withPrimaryKey { it.generateLegacyEd25519KeyPair() }
            .addEncryptionSubkey { it.generateLegacyX25519KeyPair() }
            .addEncryptionSubkey { it.generateMLKEM768X25519KeyPair() }
            .addUserId("Both <both@example.org>")
            .build()
        assertEquals(true, pgp.summary(both)["pq"])
        val ct = encrypt("x".toByteArray(), listOf(pgp.publicPart(both)))
        val ids = pgp.inspect(ByteArrayInputStream(ct)).recipientKeyIds
        val mlkem = both.keys.first { it.pgpPublicKey.algorithm == 35 }
        assertEquals(listOf(Bytes.hex(mlkem.pgpPublicKey.fingerprint).takeLast(16)), ids)
        assertEquals("x", open(ct, both, null).first)
    }

    @Test
    fun pqRecipientsWithoutAeadPreferencesStillGetAes256() {
        // زي مفاتيح sq: بتعلن SEIPDv2 من غير تفضيلات AEAD (يعني AES-128-OCB بس ضمنياً حسب RFC 9580) —
        // بس RFC 9980 بيقول المفتاح المقاوم بيدعم AES-256 ضمنياً، فبنشفّر بيه
        val noAead = object : org.bouncycastle.openpgp.api.SignatureParameters.Callback {
            override fun apply(parameters: org.bouncycastle.openpgp.api.SignatureParameters) =
                parameters.setHashedSubpacketsFunction { gen ->
                    gen.removePacketsOfType(org.bouncycastle.bcpg.SignatureSubpacketTags.PREFERRED_AEAD_ALGORITHMS)
                    gen.setPreferredSymmetricAlgorithms(false, intArrayOf(9, 7))
                    gen
                }
        }
        fun sqLike(uid: String) = OpenPGPKeyGenerator(pgp.api.implementation, 4, false, Date())
            .withPrimaryKey({ it.generateLegacyEd25519KeyPair() }, noAead)
            .addEncryptionSubkey { it.generateMLKEM768X25519KeyPair() }
            .addUserId(uid)
            .build()
        val a = sqLike("A <a@example.org>")
        val b = sqLike("B <b@example.org>")
        val (_, mech) = open(encrypt("x".toByteArray(), listOf(pgp.publicPart(a), pgp.publicPart(b))), a, null)
        assertEquals(EncryptedDataPacketType.SEIPDv2, mech.mode)
        assertEquals(9, mech.symmetricKeyAlgorithm)
        // لو فيه مستلم عادي، التفاوض العادي هو اللي بيقرر (الرسالة مش مقاومة أصلاً والواجهة بتنبّه)
        val (text, _) = open(encrypt("y".toByteArray(), listOf(pgp.publicPart(a), pgp.publicPart(classic()))), a, null)
        assertEquals("y", text)
    }

    @Test
    fun v6HybridContactWorks() {
        // v6 (RFC 9580) + ML-KEM-768+X25519 — زي مفاتيح sq الحديثة اللي توقيعها لسه Ed25519
        val v6 = OpenPGPKeyGenerator(pgp.api.implementation, true, Date())
            .withPrimaryKey { it.generateEd25519KeyPair() }
            .addSigningSubkey { it.generateEd25519KeyPair() }
            .addEncryptionSubkey { it.generateMLKEM768X25519KeyPair() }
            .addUserId("Dave <dave@example.org>")
            .build()
        val cert = pgp.parseCert(pgp.armor(pgp.publicPart(v6)).toByteArray())
        assertEquals(true, pgp.summary(cert)["pq"])
        assertEquals(6, pgp.summary(cert)["version"])
        val ct = encrypt("to v6".toByteArray(), listOf(cert))
        val (text, mech) = open(ct, v6, null)
        assertEquals("to v6", text)
        assertEquals(EncryptedDataPacketType.SEIPDv2, mech.mode)
    }

    @Test
    fun fullPqSignatureKeysAreUnsupportedNotACrash() {
        // ML-DSA (توقيع مقاوم للكوانتم): PGPainless 2.0.5 لسه مبيعرفوش
        val full = OpenPGPKeyGenerator(pgp.api.implementation, true, Date())
            .mlDsa65Ed25519MlKem768X25519Key("Eve <eve@example.org>")
            .build()
        val cert = pgp.parseCert(pgp.armor(pgp.publicPart(full)).toByteArray())
        assertFalse(pgp.isSupported(cert))
        assertEquals("ML-DSA-65+Ed25519", Pgp.algoName(30, 0))
        expectErr(Err.UNSUPPORTED) { pgp.summary(cert) }
        expectErr(Err.UNSUPPORTED) { encrypt("x".toByteArray(), listOf(cert)) }
        expectErr(Err.UNSUPPORTED) { pgp.certify(pq(), "correct horse", cert) }
    }

    @Test
    fun everyKeyOperationWorksOnPqKeys() {
        var k = pq()
        k = pgp.addUserId(k, "correct horse", "Alice Work <alice@work.example>")
        assertEquals(2, (pgp.summary(k)["uids"] as List<*>).size)
        k = pgp.setExpiry(k, "correct horse", null)
        assertNull(pgp.summary(k)["expires"])
        k = pgp.changePassphrase(k, "correct horse", "new pass 456")
        assertFalse(pgp.checkPassphrase(k, "correct horse"))
        assertTrue(pgp.checkPassphrase(k, "new pass 456"))
        assertEquals(true, pgp.summary(k)["pq"])

        // التوقيع بكل الطرق
        val text = "line one\nline two\n".toByteArray()
        for (mode in SignMode.values()) {
            val out = ByteArrayOutputStream()
            pgp.sign(ByteArrayInputStream(text), out, k, "new pass 456", mode, armor = true)
            val res = if (mode == SignMode.DETACHED) {
                pgp.verify(ByteArrayInputStream(text), null, ByteArrayInputStream(out.toByteArray()), listOf(pgp.publicPart(k)))
            } else {
                pgp.verify(ByteArrayInputStream(out.toByteArray()), ByteArrayOutputStream(), null, listOf(pgp.publicPart(k)))
            }
            assertEquals("mode $mode", SigStatus.GOOD, res.single().status)
        }

        // التوقيع على المفاتيح في الاتجاهين
        val carol = classic()
        val certifiedCarol = pgp.certify(k, "new pass 456", pgp.publicPart(carol))
        assertTrue(certifiedCarol.encoded.size > pgp.publicPart(carol).encoded.size)
        val certifiedMe = pgp.certify(carol, null, pgp.publicPart(k))
        assertEquals(true, pgp.summary(pgp.merge(pgp.publicPart(k), certifiedMe))["pq"])

        // شهادة الإلغاء والإلغاء
        val rev = pgp.revocationCertificate(k, "new pass 456")
        val revoked = pgp.merge(pgp.publicPart(k), pgp.parseCert(rev.toByteArray()))
        assertEquals(true, pgp.summary(revoked)["revoked"])
        assertEquals(false, pgp.summary(revoked)["pq"])
        expectErr(Err.CANNOT_ENCRYPT) { encrypt("x".toByteArray(), listOf(revoked)) }
        val retired = pgp.revoke(k, "new pass 456", org.pgpainless.key.util.RevocationAttributes.Reason.KEY_RETIRED, "")
        assertEquals(true, pgp.summary(retired)["revoked"])
    }

    @Test
    fun tamperedPqMessageIsRejected() {
        val alice = pq(pass = null)
        val out = ByteArrayOutputStream()
        pgp.encrypt(ByteArrayInputStream(ByteArray(4000) { 7 }), out, listOf(pgp.publicPart(alice)), null, null, armor = false, fileName = null)
        val ct = out.toByteArray()
        val bad = ct.copyOf().also { it[it.size - 40] = (it[it.size - 40].toInt() xor 0x55).toByte() }
        try {
            pgp.decrypt(ByteArrayInputStream(bad), ByteArrayOutputStream(), listOf(alice to null), null, emptyList())
            fail("tampered message accepted")
        } catch (e: CoreError) {
            assertTrue(e.code == Err.INTEGRITY || e.code == Err.BAD_DATA)
        }
        // و ML-KEM ciphertext بايظ في الـ PKESK
        val bad2 = ct.copyOf().also { it[40] = (it[40].toInt() xor 0x01).toByte() }
        try {
            pgp.decrypt(ByteArrayInputStream(bad2), ByteArrayOutputStream(), listOf(alice to null), null, emptyList())
            fail("tampered PKESK accepted")
        } catch (e: CoreError) {
            // أي كود — المهم ميتفكش وميقعش
        }
    }
}
