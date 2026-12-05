**English** · العربي تحت

# Roadmap

## 1.0 (done)

Profiles (each with its own keys, contacts and optional password), key generation and management, contacts that live
in one profile or in all of them, verification by QR / fingerprint comparison, certification, text and file
encryption / decryption / signing / verification, encrypted backups, Arabic + English, no internet permission.

## Coming soon

- **Keys that resist future quantum computers**: a new key type with hybrid encryption, ML-KEM + X25519 as specified
  in RFC 9980, offered next to today's keys (Curve25519 stays the default). A message to such a key can only be read
  if both ML-KEM and X25519 are broken, so it is never weaker than today's keys. The vault on the phone and the
  backups already use only symmetric cryptography (AES-256, Argon2id), which quantum computers don't break.
- **A message is only as strong as its weakest recipient**: if one recipient (or your own key) is an ordinary key, a
  quantum computer could open the whole message. Shen will mark a message as quantum-resistant only when every
  recipient, you included, has a quantum-resistant key, and will warn otherwise.
- **Contacts' quantum-resistant keys** (RFC 9980): import them and encrypt to them.
- **Quantum-resistant signatures** (ML-DSA): once the OpenPGP library Shen uses supports them. Signatures can only be
  forged once a quantum computer exists, so they are less urgent than encryption.
- **Kleopatra / GnuPG**: ordinary keys keep working with them in both directions. GnuPG uses its own quantum-resistant
  format (LibrePGP Kyber), not RFC 9980, so quantum-resistant messages between Shen and Kleopatra will come only when
  the two formats meet in the libraries.
- Updating the cryptographic libraries to their latest versions.
- Stronger protection against password guessing on every screen that asks for a password.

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

## قريباً

- **مفاتيح مقاومة لكمبيوترات الكوانتم**: نوع مفتاح جديد بتشفير هجين ML-KEM + X25519 حسب RFC 9980، كاختيار جنب
  المفاتيح الحالية (Curve25519 هيفضل الافتراضي). الرسالة المتشفّرة للمفتاح ده متتفكش غير لو ML-KEM و X25519
  الاتنين اتكسروا، فعمرها ما هتبقى أضعف من المفاتيح الحالية. الخزنة على الموبايل والنسخ الاحتياطي أصلاً بتستخدم
  تشفير متماثل بس (AES-256 و Argon2id)، والكوانتم مبيكسرهوش.
- **الرسالة قوتها على قد أضعف مستلم**: لو مستلم واحد (أو مفتاحك إنت) مفتاحه عادي، كمبيوتر الكوانتم يقدر يفتح
  الرسالة كلها. شِن هيعلّم الرسالة إنها مقاومة للكوانتم بس لو كل المستلمين، وإنت معاهم، عندهم مفاتيح مقاومة،
  وغير كده هينبّهك.
- **مفاتيح جهات الاتصال المقاومة للكوانتم** (RFC 9980): استيرادها والتشفير ليها.
- **توقيعات مقاومة للكوانتم** (ML-DSA): لما مكتبة OpenPGP اللي شِن بيستخدمها تدعمها. التوقيع مينفعش يتزوّر غير
  بعد ما كمبيوتر الكوانتم يبقى موجود فعلاً، فهو أقل استعجالاً من التشفير.
- **كيلوباترا و GnuPG**: المفاتيح العادية هتفضل شغالة معاهم في الاتجاهين. GnuPG بيستخدم صيغة لوحده للكوانتم
  (LibrePGP Kyber) مش RFC 9980، فالرسايل المقاومة للكوانتم بين شِن وكيلوباترا هتيجي لما الصيغتين يتقابلوا في
  المكتبات.
- تحديث مكتبات التشفير لآخر نسخها.
- حماية أقوى من تخمين كلمات السر في كل شاشة بتطلب كلمة سر.

## مش في الخطة

- **البحث عن المفاتيح أونلاين** (WKD والسيرفرات): شِن هيفضل من غير إنترنت خالص ومن غير صلاحية INTERNET. المفاتيح
  بتتبادل كملفات أو نص أو QR.
- **نسخ للكمبيوتر**: شِن لأندرويد بس — على الكمبيوتر فيه كيلوباترا.

</div>
