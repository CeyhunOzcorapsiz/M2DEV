using System;
using System.Collections.Generic;
using System.Linq;
using Rokin2.Network;
using Rokin2.Protocol;

namespace Rokin2.Game
{
    public class MailEntry
    {
        public uint Id { get; set; }
        public string Sender { get; set; } = string.Empty;
        public string Title { get; set; } = string.Empty;
        public uint CreatedTime { get; set; }
        public MailboxKind Kind { get; set; }
        public bool IsRead { get; set; }
        public bool IsClaimed { get; set; }
        public ItemInstance? AttachedItem { get; set; }
        public uint AttachedAmount { get; set; }
    }

    public class MailboxController
    {
        private readonly INetworkClient _network;
        private readonly List<MailEntry> _mails = new();
        private uint _sequenceCounter = 1;

        public IReadOnlyList<MailEntry> Mails => _mails;
        public int UnreadCount => _mails.Count(m => !m.IsRead);
        public int ClaimableCount => _mails.Count(m => !m.IsClaimed && m.AttachedItem != null);

        public event Action? OnMailboxUpdated;

        public MailboxController(INetworkClient network)
        {
            _network = network;
        }

        public void RefreshList(uint cursor = 0)
        {
            var req = CGMailboxRequest.CreateList(++_sequenceCounter, cursor);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.Mailbox, in req);
            _network.SendRaw(raw);
        }

        public void ClaimAttachment(uint mailId)
        {
            var mail = _mails.FirstOrDefault(m => m.Id == mailId);
            if (mail == null || mail.IsClaimed)
                return;

            var req = CGMailboxRequest.CreateClaim(++_sequenceCounter, mailId);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.Mailbox, in req);
            _network.SendRaw(raw);
        }

        public void HandleListResult(IEnumerable<MailEntry> entries)
        {
            _mails.Clear();
            _mails.AddRange(entries);
            OnMailboxUpdated?.Invoke();
        }

        public void HandleClaimSuccess(uint mailId)
        {
            var mail = _mails.FirstOrDefault(m => m.Id == mailId);
            if (mail != null)
            {
                mail.IsClaimed = true;
                mail.AttachedItem = null;
                mail.AttachedAmount = 0;
                OnMailboxUpdated?.Invoke();
            }
        }

        public void MarkAsRead(uint mailId)
        {
            var mail = _mails.FirstOrDefault(m => m.Id == mailId);
            if (mail != null && !mail.IsRead)
            {
                mail.IsRead = true;
                OnMailboxUpdated?.Invoke();
            }
        }

        public void AddMailLocally(MailEntry mail)
        {
            _mails.Insert(0, mail);
            OnMailboxUpdated?.Invoke();
        }
    }
}
