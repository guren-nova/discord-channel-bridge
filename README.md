# discord-channel-bridge
DiscordSRVと併用可能なDiscordチャンネルブリッジBotです。

本Botは、2つのDiscordチャンネル間でメッセージを双方向に転送します。

主な用途：
- Minecraftサーバー（DiscordSRV）と別サーバー間のチャット共有
- 複数コミュニティ間のリアルタイム連携
- Webhook経由の高再現転送

機能：
- メイン → サブ：Webhook完全再現転送（Bot/Embed/画像対応）
- サブ → メイン：Embed形式転送
- 添付ファイル対応
- Webhook無視機能
- ループ防止機能

DiscordSRVのメッセージも正しく転送される設計になっています。
