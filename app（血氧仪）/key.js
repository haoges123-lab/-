const crypto = require('crypto')

function createCommonToken(params) {

    if (!params.author_key) {
        console.error("缺少 author_key");
        return "";
    }

    const access_key = Buffer.from(params.author_key, "base64");

    const version = '2022-05-01';
    const method = 'sha1';

    // HTTP 接口只需要 products/产品ID
    const res = `products/${params.product_id}`;

    const et = Math.ceil((Date.now() + 365 * 24 * 3600 * 1000) / 1000);

    const StringToSign = et + "\n" + method + "\n" + res + "\n" + version;

    let sign = crypto.createHmac('sha1', access_key)
        .update(StringToSign)
        .digest('base64');

    const encodedRes = encodeURIComponent(res);
    const encodedSign = encodeURIComponent(sign);

    return `version=${version}&res=${encodedRes}&et=${et}&method=${method}&sign=${encodedSign}`;
}

module.exports = { createCommonToken };