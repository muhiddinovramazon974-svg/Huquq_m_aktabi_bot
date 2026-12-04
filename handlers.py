@router.message(F.text == "⭐ Test va imtihon")
async def test_menu(message: Message):
    await message.answer(
        "⭐ TEST VA IMTIHONLAR\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "📝 Mavzulashtirilgan testlar\n"
        "📚 Aralash testlar\n"
        "🎓 Yakuniy imtihonlar\n"
        "📊 Natijalar va tahlil\n"
        "📈 Testlar tarixi\n\n"
        "Test topshirish interfeysi hali ulanmagan."
    )
