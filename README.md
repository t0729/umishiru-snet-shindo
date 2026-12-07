# Umishiru to Shindo

## 概要
海しるの強震動情報レイヤーを取得し、S-netの観測震度を抽出します。  
観測震度の情報は、httpサーバーから取得できます。  

## リリースノート
[こちら](https://github.com/t0729/umishiru-snet-shindo/blob/main/release_notes.md)から確認できます。

## 必要なもの
- Python
### 必要なパッケージ
- aiohttp
- requests
- numpy
- Flask
- flask-cors
- Pillow
### パッケージのインストール
```
pip install aiohttp requests numpy Flask flask-cors Pillow
```

## 使用方法
1. [ダウンロード](https://github.com/t0729/umishiru-snet-shindo/archive/refs/heads/main.zip)します
2. 解凍して、main.pyを実行します
3. 10秒程度待ちます
4. http://127.0.0.1:5000/shindo にアクセスします  

30秒ごとに情報を取得します。

## レスポンス
|   キー名   |             内容             |
|     ---     |            ---            |
| 観測点コード | 観測震度(`null`の場合もあり) |
|   `time`   |           更新時刻           |

レスポンス例：
``` json
{
    "N.S1N01": "-3.0",
    "N.S1N02": "-2.5",
    "N.S1N03": null,
    "time": "20260101000000"
}
```
観測点コードは[こちら](https://github.com/t0729/umishiru-snet-shindo/blob/main/snet_msil.csv)を確認してください。  
観測震度が取得できない場合、`null`となります。

## その他
### 使用について
このプログラムを使用したり、参考にする場合、クレジットを記載してください。  

>[!CAUTION]
>[海洋状況表示システム利用規約](https://www.msil.go.jp/msil/Data/kiyaku_ja.pdf)に従い、出典を必ず記載してください。  
>例: 海洋状況表示システム ( https://www.msil.go.jp/ )

### 安定性について
このプログラムの安定性や信頼性は、一切保証できません。  
**自己責任で**使用してください。

### 問い合わせ先
- [X](https://x.com/t0729_)

## クレジット
### 情報元
海しる 強震動情報レイヤー  
https://www.msil.go.jp/map/ja/