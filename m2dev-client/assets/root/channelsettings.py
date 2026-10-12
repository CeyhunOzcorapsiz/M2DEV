"""Targets are bound to the explicitly selected realm, never inferred from equal IPs."""
def Targets(stream, catalog):
    realm=getattr(stream,"channelRealm",None)
    if realm is None: return []
    region, server=realm
    try:
        auth=catalog.REGION_AUTH_SERVER_DICT[region][server]
        if (auth["ip"],auth["port"])!=(stream.account_addr,stream.account_port): return []
        channels=catalog.REGION_DICT[region][server]["channel"]
        return [(number,entry["name"],entry["ip"],entry["tcp_port"])
                for number,entry in sorted(channels.items()) if type(number) is int and
                1<=number<=32 and type(entry["tcp_port"]) is int and 1<=entry["tcp_port"]<=65535]
    except (KeyError,TypeError):
        return []

MESSAGES=("Kanal geçişi onaylandı.","Kanal geçersiz.","Zaten bu kanaldasın.",
          "Şu an geçiş yapılamaz. Açık işlemleri kapat ve biraz bekle.",
          "Zindandan çıktıktan sonra kanal değiştir.","Kanal değiştirmek için partiden ayrıl.",
          "Savaştan sonra 10 saniye bekle.","Hedef kanal çevrimdışı.")
