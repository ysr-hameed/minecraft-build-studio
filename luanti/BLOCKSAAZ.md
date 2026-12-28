# Connect @blocksaaz once

GitHub runs the build at 7:15 am India time and uploads after recording and checks finish. No ChatGPT session, vidIQ account, running laptop or separate video host is needed. Only the scheduled job can upload. A manual build or push produces files only.

**Uploads start disabled.** Add the credentials for the platforms you want, test them, then turn on the switch in step 3. The publisher accepts only [YouTube @blocksaaz](https://www.youtube.com/@blocksaaz) and [Instagram @blocksaaz](https://www.instagram.com/blocksaaz/). If a handle changes, publishing to that platform stops.

## 1. Connect your accounts

Open [GitHub → Settings → Secrets and variables → Actions → New repository secret](https://github.com/ysr-hameed/minecraft-build-studio/settings/secrets/actions/new). Add each value separately. Never put a key in a workflow input, issue, file, screenshot or chat. Keep write access to main restricted to people you trust with your channels. A change to workflow code can read these secrets.

| Repository secret | What goes in it |
|---|---|
| `BLOCKSAAZ_YT_CLIENT_ID` | Web client ID from your Google Cloud project |
| `BLOCKSAAZ_YT_CLIENT_SECRET` | Secret from that same client |
| `BLOCKSAAZ_YT_REFRESH_TOKEN` | Google refresh token for the BlockSaaz YouTube channel |
| `BLOCKSAAZ_IG_PAGE_TOKEN` | Facebook Page access token for the Page linked to Instagram @blocksaaz |

### YouTube

1. In your own [Google Cloud project](https://console.cloud.google.com/apis/library/youtube.googleapis.com), enable YouTube Data API v3. Set up the Google Auth Platform consent screen. Use **In production** for ongoing use. An external app in Testing can issue a refresh token that expires in seven days. Complete any checks Google requires.
2. Under [Clients](https://console.cloud.google.com/auth/clients) create an OAuth client of type **Web application**. Add `https://developers.google.com/oauthplayground` as an authorized redirect URI. Save the client ID and client secret as the first two repository secrets above.
3. Open [Google OAuth Playground](https://developers.google.com/oauthplayground/). Click the gear, select **Use your own OAuth credentials**, enter that client ID and secret, choose **Offline** access and force consent. The shared Playground client is temporary.
4. Request these two scopes together, separated by a space.

   ```text
   https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/youtube.upload
   ```

5. Click **Authorize APIs**. Choose the Google login that owns the channel and select **BlockSaaz** if Google offers more than one channel. Click **Exchange authorization code for tokens**. Save the **refresh token** as the third secret. The short-lived access token will be requested automatically.
6. Check your [YouTube Studio](https://studio.youtube.com/) audience settings before enabling uploads. The workflow leaves the audience field unset unless you set the variable below.

### Instagram

1. Use a **Creator or Business** account for @blocksaaz. Link it to a Facebook Page you manage. This connection lets the runner send the MP4 directly to Meta without making a public file link. No Facebook post is created.
2. In [Meta for Developers](https://developers.facebook.com/apps/) use your app with **Instagram API with Facebook Login** and Facebook Login for Business. Give the account access to your app and Page. Follow [Meta's publishing requirements](https://developers.facebook.com/docs/instagram-platform/content-publishing/) for any extra review or permissions your business needs.
3. In [Graph API Explorer](https://developers.facebook.com/tools/explorer/) choose that app. Request a user token with `pages_show_list`, `pages_read_engagement`, `instagram_basic` and `instagram_content_publish`. Choose the Page linked to @blocksaaz.
4. Use Meta's [Access Token Debugger](https://developers.facebook.com/tools/debug/accesstoken/) to extend the user token where available. With that long-lived user token in Explorer, make this GET request.

   ```text
   me/accounts?fields=name,access_token,instagram_business_account{id,username}
   ```

5. Find the Page whose Instagram username is **blocksaaz**. Save its **Page access_token** as the fourth secret. Check the expiry in the debugger. Replace this secret if Meta revokes it or it expires. Do not use an app token or an Instagram password.

## 2. Check without posting

Open [Check BlockSaaz accounts](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/blocksaaz.yml) → **Run workflow** → **main** → **both**. Choose a single platform if you only connected one. This verifies the signed-in identities. The YouTube channel ID must match the channel resolved by handle. The Instagram profile must belong to the authorized Page. Neither test uploads a video. Only a real upload can confirm final publishing permission and processing.

## 3. Turn on daily publishing

Open [Actions variables](https://github.com/ysr-hameed/minecraft-build-studio/settings/variables/actions) → **New repository variable**. Use variables only for these non-secret controls.

| Name | Value |
|---|---|
| `BLOCKSAAZ_PUBLISH` | Set to `both` for a daily YouTube tutorial, YouTube Short and Instagram Reel. Use `youtube` or `instagram` for just one platform. Delete the variable or use `off` to stop uploads. |
| `BLOCKSAAZ_YT_VISIBILITY` | Optional. Defaults to `public`. Set `private` or `unlisted` for both YouTube videos. Instagram posts are public, even if YouTube is private. |
| `BLOCKSAAZ_YT_KIDS` | Optional. Use `yes` for made for kids or `no` for general audience, only if accurate for the whole series. |
| `JUNIPER_DAILY` | Set to `off` to pause both filming and publishing. |

**Enabling publishing sends future videos and their generated captions automatically with no review step.** Make sure you have rights to the material and follow [YouTube's terms](https://www.youtube.com/t/terms), [Community Guidelines](https://www.youtube.com/howyoutubeworks/policies/community-guidelines/) and [Instagram's terms](https://help.instagram.com/581066165581870). The credits disclose scripted Luanti footage and AI assistance. The [daily series](DAILY.md) reuses building patterns. Check the output periodically for accuracy and repetition. Changing a variable affects future runs. Cancel an active run separately if needed.

## How to check or fix a run

- Open [Juniper Luanti recording](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml). Check each publish job and the actual channels. Acceptance by an API does not guarantee playback, reach or monetization. The Studio artifact stays available for three days even if posting fails.
- A failed authorization or wrong handle stops that destination before it sends media. Fix the secret, repeat step 2 and rerun the failed job on the same India date. The other destinations can finish independently.
- Before sending video, GitHub saves a small artifact named `blocksaaz-YYYY-MM-DD-destination`. A retry stops if that marker exists, even after a timeout. Check your channel first. Only if you confirm the upload is missing, delete that one marker and retry the failed job that day. Old recordings cannot publish on a later date.
- Google and Meta may revoke access. Reconnect the affected account if needed. Watch GitHub notification emails. [GitHub may pause schedules](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) after 60 days without repository activity. Re-enable the schedule in Actions if that happens.
- To disconnect, switch publishing off, cancel pending runs, delete the four repository secrets and revoke access in your Google and Meta account settings.
