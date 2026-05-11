const functions = require('firebase-functions');
const admin = require('firebase-admin');
const textToSpeech = require('@google-cloud/text-to-speech');
const { Storage } = require('@google-cloud/storage');
const fs = require('fs');
const util = require('util');
const path = require('path');
const os = require('os');

admin.initializeApp();
const client = new textToSpeech.TextToSpeechClient();
const storage = new Storage();

exports.processTextMessage = functions.firestore
    .document('messages/{messageId}')
    .onCreate(async (snap, context) => {
        const newValue = snap.data();

        if (newValue.type !== 'text') return null;

        const text = newValue.text;
        const request = {
            input: { text: text },
            voice: { languageCode: 'en-US', ssmlGender: 'NEUTRAL' },
            audioConfig: { audioEncoding: 'MP3' },
        };

        const [response] = await client.synthesizeSpeech(request);
        const fileName = `tts_${context.params.messageId}.mp3`;
        const tempFilePath = path.join(os.tmpdir(), fileName);

        const writeFile = util.promisify(fs.writeFile);
        await writeFile(tempFilePath, response.audioContent, 'binary');

        const bucket = admin.storage().bucket();
        await bucket.upload(tempFilePath, {
            destination: `messages/${fileName}`,
            metadata: { contentType: 'audio/mpeg' }
        });

        const file = bucket.file(`messages/${fileName}`);
        const [url] = await file.getSignedUrl({
            action: 'read',
            expires: '03-01-2500'
        });

        return snap.ref.update({
            type: 'voice',
            url: url,
            textOriginal: text,
            processed: true
        });
    });
