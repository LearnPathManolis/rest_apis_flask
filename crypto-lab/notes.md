# Notes

## Step 14: someone hacks the server that receives the webhooks. Can they send fake webhooks to other receivers?

**With HMAC:** it depends on the secret.
- If all receivers have the same secret, yes. The hacker finds it on my server and can sign fake messages for everyone.
- If every receiver has its own secret, they can fake messages only to my server. Stripe does it like this.

**With Ed25519:** no. My server has only the public key, and it can check a signature but not make one. The private key is only on the sender's server.

**So when do I use which?**
- HMAC is simple and good when there are only two sides.
- Signatures are better when many receivers have to check the same sender.

**What Ed25519 doesn't stop:** a receiver can pass a real signed message on to another receiver while it is still fresh. So the message should also say who it is for.

## Step 17: why does mkcert remove the warning, and why must the key of its CA never leave my laptop?

**Why it works:** a browser trusts a certificate if it trusts the CA that signed it. `mkcert -install` makes a small CA on my laptop and adds it to the list my computer trusts. Then mkcert signs the certificate for myapi.test with that CA, so the browser accepts it. Other computers don't have this CA, so they still show a warning.

**Why the key must stay on my laptop:** my laptop trusts everything this CA signs, not only myapi.test. Someone with the key could make a certificate for my bank or my email, and my browser would show no warning. So I never share it, never put it in git, and I use `mkcert -uninstall` when I don't need it anymore.

## Step 21: my RPO and RTO

**RPO (how much data can I lose?):** if I back up once a day, up to 24 hours. If the database breaks right before the next backup, everything new from that day is gone. To lose less, I have to back up more often.

**RTO (how long until it works again?):** the restore script is very fast, because my database is small. In a test with 500 fake users it took 0.01 seconds. But the script is the small part. I also have to notice the problem, find the key, stop the app, copy the file and check that it works. I guess about 10 minutes, and I should practise it once to know the real time.
