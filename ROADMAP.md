**English** · العربي تحت

# Roadmap

## 1.0 (done)

Profiles (each with its own keys, contacts and optional password), key generation and management, contacts that live
in one profile or in all of them, verification by QR / fingerprint comparison, certification, text and file
encryption / decryption / signing / verification, encrypted backups, Arabic + English, no internet permission.

## 1.3 (done)

- **Keys that resist future quantum computers**: a new key type, "Ed25519 + ML-KEM", with hybrid encryption
  (ML-KEM-768 + X25519, RFC 9980) next to today's keys (Curve25519 stays the default). A message to such a key can only
  be read if both ML-KEM and X25519 are broken. The vault on the phone and the backups already use only symmetric
  cryptography (AES-256, Argon2id), which quantum computers don't break.
- **A message is only as strong as its weakest recipient**: Shen marks a message as quantum-resistant only when every
  recipient, you included, has a quantum-resistant key, and warns otherwise.
- **Contacts' quantum-resistant keys** (RFC 9980, v4 and v6): import them and encrypt to them — only to their ML-KEM
  key, even when the key also has an ordinary one.
- On a computer these keys work with Sequoia (`sq`); tests check it in both directions.
- Cryptographic libraries updated (PGPainless 2.0.5, Bouncy Castle 1.87).
- An attempt limit on every password: the master password (also when asked again), profile passwords and key
  passphrases.

## Coming soon

- **Quantum-resistant signatures** (ML-DSA): once the OpenPGP library Shen uses supports them. Signatures can only be
  forged once a quantum computer exists, so they are less urgent than encryption. Until then, keys whose signatures
  are ML-DSA can't be imported.
- **Kleopatra / GnuPG**: ordinary keys keep working with them in both directions, and they verify the signatures of
  quantum-resistant keys. GnuPG uses its own quantum-resistant format (LibrePGP Kyber), not RFC 9980, so
  quantum-resistant messages between Shen and Kleopatra will come only when the two formats meet in the libraries.
  GnuPG 2.5.23 added an experimental RFC 9980 mode (`--allow-9980`), but as of 2.5.24 it doesn't work with Shen or
  Sequoia: it can't import ML-KEM secret keys, and what it writes in that mode doesn't follow RFC 9580.

## Not planned

- **Online key lookup** (WKD, keyservers): Shen stays fully offline, with no INTERNET permission. Keys are exchanged
  as files, text or QR codes.
- **Desktop builds**: Shen is Android only — on the desktop there is Kleopatra.

Ideas and votes are welcome in the issues.

---

<div dir="rtl">

# خطة التطوير

## الإصدار 1.0 (خلص)

بروفايلات (كل واحد بمفاتيحه وجهات اتصاله وكلمة سر اختيارية)، إنشاء وإدارة المفاتيح، جهات اتصال في بروفايل واحد أو
في الكل، التأكد بالـ QR أو بمقارنة البصمة، التوقيع على المفاتيح، تشفير وفك وتوقيع وتحقق للنصوص والملفات، نسخ
احتياطي متشفّر، عربي وإنجليزي، ومن غير صلاحية إنترنت.

## الإصدار 1.3 (خلص)

- **مفاتيح مقاومة لكمبيوترات الكوانتم**: نوع مفتاح جديد "Ed25519 + ML-KEM" بتشفير هجين (ML-KEM-768 + X25519 حسب
  RFC 9980) جنب المفاتيح الحالية (Curve25519 فاضل الافتراضي). الرسالة المتشفّرة للمفتاح ده متتفكش غير لو ML-KEM
  و X25519 الاتنين اتكسروا. الخزنة على الموبايل والنسخ الاحتياطي أصلاً بيستخدموا تشفير متماثل بس (AES-256
  و Argon2id)، والكوانتم مبيكسرهوش.
- **الرسالة قوتها على قد أضعف مستلم**: شِن بيعلّم الرسالة إنها مقاومة للكوانتم بس لو كل المستلمين، وإنت معاهم،
  عندهم مفاتيح مقاومة، وغير كده بينبّهك.
- **مفاتيح جهات الاتصال المقاومة للكوانتم** (RFC 9980، v4 و v6): استيرادها والتشفير ليها — لمفتاح ML-KEM بتاعهم
  بس، حتى لو المفتاح فيه مفتاح عادي كمان.
- على الكمبيوتر المفاتيح دي شغالة مع Sequoia (`sq`)، والتيستات بتتأكد من ده في الاتجاهين.
- تحديث مكتبات التشفير (PGPainless 2.0.5 و Bouncy Castle 1.87).
- حد للمحاولات الغلط في كل كلمة سر: الرئيسية (حتى لما بتتطلب تاني)، وكلمة سر البروفايل، وكلمة سر المفتاح.

## قريباً

- **توقيعات مقاومة للكوانتم** (ML-DSA): لما مكتبة OpenPGP اللي شِن بيستخدمها تدعمها. التوقيع مينفعش يتزوّر غير
  بعد ما كمبيوتر الكوانتم يبقى موجود فعلاً، فهو أقل استعجالاً من التشفير. ولحد ساعتها، المفاتيح اللي توقيعها
  ML-DSA مبتتستوردش.
- **كيلوباترا و GnuPG**: المفاتيح العادية فاضلة شغالة معاهم في الاتجاهين، وبيتحققوا من توقيعات المفاتيح المقاومة.
  GnuPG بيستخدم صيغة لوحده للكوانتم (LibrePGP Kyber) مش RFC 9980، فالرسايل المقاومة للكوانتم بين شِن وكيلوباترا
  هتيجي لما الصيغتين يتقابلوا في المكتبات. GnuPG 2.5.23 زوّد وضع تجريبي لـ RFC 9980 (`--allow-9980`)، بس لحد
  2.5.24 مش شغال مع شِن ولا مع Sequoia: مبيعرفش يستورد مفاتيح ML-KEM السرية، واللي بيكتبه في الوضع ده مش ماشي
  على RFC 9580.

## مش في الخطة

- **البحث عن المفاتيح أونلاين** (WKD والسيرفرات): شِن هيفضل من غير إنترنت خالص ومن غير صلاحية INTERNET. المفاتيح
  بتتبادل كملفات أو نص أو QR.
- **نسخ للكمبيوتر**: شِن لأندرويد بس — على الكمبيوتر فيه كيلوباترا.

</div>
