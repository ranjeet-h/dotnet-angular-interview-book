# HTTPS, TLS, HSTS and security headers

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A user logs in over the free Wi-Fi at a railway station. With plain HTTP, anyone nearby can read the password as it travels. They can also change the page on the way.

HTTPS locks the channel, and a few headers close other gaps.

## The idea in plain words

HTTP is a postcard: anyone handling it can read it. HTTPS is a sealed envelope with a checked address.

- **TLS** is the protocol that encrypts the connection.
- **HTTPS** is HTTP sent over TLS.
- **HSTS** tells the browser to use only HTTPS for your site.

## How it works

1. The browser connects and says which TLS versions it supports.
2. The server sends its **certificate**. This file proves the server owns the domain.
3. A trusted **certificate authority** has signed the certificate.
4. Both sides agree on a shared key.
5. All data is encrypted with that key.

TLS gives three things: privacy, integrity (nothing changed) and proof of the server's identity.

The first visit may still use HTTP. HSTS fixes later visits: the browser remembers to use HTTPS.

| Header | What it does |
| --- | --- |
| `Strict-Transport-Security` | HTTPS only, for a set time |
| `Content-Security-Policy` | Limits where scripts, styles and frames come from |
| `X-Content-Type-Options: nosniff` | Stops the browser from guessing file types |
| `frame-ancestors` (in CSP) or `X-Frame-Options` | Stops other sites from framing your page |
| `Referrer-Policy` | Limits what address is sent to other sites |

**Clickjacking** means your page is hidden in a frame, so the user clicks without knowing.

## Code you would write at work

ASP.NET Core 6 and later:

```csharp
var app = builder.Build();

if (!app.Environment.IsDevelopment())
{
    app.UseHsts(); // not in development: browsers remember it
}
app.UseHttpsRedirection();

app.Use(async (context, next) =>
{
    var headers = context.Response.Headers;
    headers["X-Content-Type-Options"] = "nosniff";
    headers["Referrer-Policy"] = "strict-origin-when-cross-origin";
    headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'";
    await next();
});
```

Test the content security policy first. A strict one can break an Angular app's styles. Use `Content-Security-Policy-Report-Only` to see problems without blocking.

In IIS, for classic apps, headers go in `web.config`:

```xml
<system.webServer>
  <httpProtocol>
    <customHeaders>
      <remove name="X-Powered-By" />
      <add name="X-Content-Type-Options" value="nosniff" />
    </customHeaders>
  </httpProtocol>
</system.webServer>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.5.x and older targets | TLS 1.2 is not enabled by default for outgoing calls. | "Calls to newer APIs can fail until we enable it or upgrade." |
| .NET Framework 4.6 to 4.6.2 targets | TLS 1.0 to 1.2 are enabled by default. | "We should still not hard-code old versions." |
| .NET Framework 4.7 and later targets | Windows picks the TLS version. | "Leave the choice to the operating system." |
| ASP.NET Core 2.1 and later | `UseHttpsRedirection` and `UseHsts` in the templates. | "HTTPS is the default now." |

TLS 1.0 and 1.1 are deprecated. Use TLS 1.2 or 1.3.

## Interview questions

### Q1. How does HTTPS work?

**Say this first:** The browser and server do a TLS handshake. The server proves who it is with a certificate, and both agree on a key. After that, all traffic is encrypted.

<details>
<summary>Deeper answer</summary>

Public key cryptography is used to prove identity and agree on the key. Faster symmetric encryption then protects the data. Symmetric means both sides use the same key. TLS 1.3 needs fewer round trips than 1.2.

</details>

**Follow-ups:**
- What does HTTPS hide, and what does it not? (The host name is usually visible. Paths and bodies are hidden.)
- What is a certificate authority?

**Avoid saying:** "HTTPS means the site is safe." A bad site can have HTTPS too.

### Q2. What is HSTS?

**Say this first:** It is a response header that tells the browser to use only HTTPS for this site. It applies for the time given in `max-age`. It stops a downgrade to HTTP.

<details>
<summary>Deeper answer</summary>

`includeSubDomains` covers subdomains. The **preload list** is built into browsers, so even the first visit uses HTTPS. It is hard to undo, so add it only when every subdomain supports HTTPS.

</details>

**Follow-ups:**
- Why not use it in development?
- What is the difference from a redirect? (A redirect needs one unsafe request first.)

**Avoid saying:** "HSTS encrypts the data." TLS does that.

### Q3. Is redirecting HTTP to HTTPS enough for an API?

**Say this first:** No. The first request already travelled unprotected, with its headers and body. For APIs, it is better to refuse HTTP, or not listen on it.

<details>
<summary>Deeper answer</summary>

Browsers follow redirects and obey HSTS. Many API clients ignore HSTS, and they may have sent a token before the redirect. In Azure App Service, turn on "HTTPS only" and set a minimum TLS version.

</details>

**Follow-ups:**
- Where does TLS end behind a load balancer?
- How does your app know the original scheme? (Forwarded headers.)

**Avoid saying:** "The redirect protects the first request." It happens after the request arrived.

### Q4. Which security headers do you set?

**Say this first:** HSTS, a content security policy, `nosniff`, frame protection and a referrer policy. I also remove headers that reveal server versions.

<details>
<summary>Deeper answer</summary>

`X-XSS-Protection` is out of date and not needed. `Permissions-Policy` limits features such as camera and location. For an API that returns only JSON, fewer headers matter.

</details>

**Follow-ups:**
- How do you check your headers? (Browser network tab or a scanner.)
- What does CSP protect against?

**Avoid saying:** "The framework sets them all." By default it does not.

### Q5. What is a content security policy?

**Say this first:** It is a header that lists allowed sources for scripts and other content. If an attacker injects a script from elsewhere, the browser blocks it. It is a second line of defence against XSS.

<details>
<summary>Deeper answer</summary>

Avoid `unsafe-inline` and `unsafe-eval` for scripts. Angular supports a **nonce**, a random value per response, for its styles. Roll out in report-only mode first.

</details>

**Follow-ups:**
- Why might your app break after adding it?
- Does CSP replace output encoding? (No.)

**Avoid saying:** "`default-src *` is a good start." It allows everything.

### Q6. A call to another service fails with a TLS error. How do you check?

**Say this first:** I read the inner exception. Then I check the certificate dates, the host name, the trust chain and the TLS versions on both sides.

<details>
<summary>Deeper answer</summary>

Old servers or old .NET Framework targets often miss TLS 1.2. A self-signed or internal certificate may not be trusted on a new server. Install the right certificate. Do not turn off validation.

</details>

**Follow-ups:**
- What is wrong with a callback that always returns `true`?
- What is a man-in-the-middle attack?

**Avoid saying:** "I disable certificate validation in code." That removes the protection completely.

### Q7. What happens during a TLS handshake?

**Say this first:** The client and server agree on a version and method, the server proves who it is, and both derive shared keys. Then the data is encrypted with those keys.

<details>
<summary>Deeper answer</summary>

The certificate's key pair proves identity. A fast shared key encrypts the traffic, because public-key work is slow. TLS 1.3 needs fewer round trips than TLS 1.2 and removes old, weak methods.

</details>

**Follow-ups:**
- What does the browser check in a certificate? (Name, dates, a trusted signer and whether it was revoked.)

**Avoid saying:** "The server sends its private key to the browser." It never leaves the server.

### Q8. A certificate expires tonight. How do you avoid this next time?

**Say this first:** I replace it now, check where else it is used, and add automatic renewal with an alert well before expiry.

<details>
<summary>Deeper answer</summary>

Azure App Service can issue and renew managed certificates for custom domains, with some limits. Key Vault can store certificates and send expiry events. Keep a list of every certificate and its owner.

</details>

**Follow-ups:**
- Would you turn off certificate validation to restore service? (No.)

**Avoid saying:** "We just skip the check in code until it is renewed."

## Mistakes in real projects

- **Certificate checks switched off "for testing" and shipped.** Fix: use a proper test certificate.
- **A certificate expires on a holiday.** Fix: alerts and automatic renewal.
- **Mixed content: an HTTPS page loading HTTP files.** Fix: use HTTPS for every link.
- **Redirect loop behind a proxy.** Fix: configure forwarded headers.

## Compare with

| | TLS | HSTS | CSP |
| --- | --- | --- | --- |
| Protects | Data in transit | Against using HTTP | Against unwanted content |
| Set where | Server certificate | Response header | Response header |

## Where I used this

- How did your app get and renew its certificate?
- Did an upgrade or a partner force you to move to TLS 1.2?
- Which headers did a security scan ask you to add?
- Where did TLS end: app, IIS or gateway?

## Remember this

- HTTPS everywhere, TLS 1.2 or newer.
- HSTS in production.
- CSP, `nosniff` and frame protection.
- Never turn off certificate validation.
